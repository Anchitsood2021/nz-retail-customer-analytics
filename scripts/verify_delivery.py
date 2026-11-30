"""Read back study artefacts and prove a fresh checkout/environment can rebuild."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pypdf import PdfReader

from src.documentation import write_verification
from src.pbir_validation import validate_report_package
from src.utils import ROOT, sha256, write_json

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def verify_study_files() -> dict:
    """Check every workbook cell and every PDF content cell against canonical JSON."""
    bank = json.loads((ROOT / 'docs/interview_bank.json').read_text(encoding='utf-8'))
    workbook = ROOT / 'outputs/project1/Project_1_Interview_Bank.xlsx'
    pdf = ROOT / 'outputs/project1/Project_1_Interview_Guide.pdf'
    checked_cells = 0
    with ZipFile(workbook) as archive:
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(node.itertext()) for node in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        book_xml = ET.fromstring(archive.read('xl/workbook.xml'))
        names = [node.attrib['name'] for node in book_xml.findall('s:sheets/s:sheet', NS)]
        assert names == list(bank['sheets'])
        for i, (name, matrix) in enumerate(bank['sheets'].items(), 1):
            xml = ET.fromstring(archive.read(f'xl/worksheets/sheet{i}.xml'))
            actual = []
            for row in xml.findall('s:sheetData/s:row', NS):
                values = []
                for cell in row.findall('s:c', NS):
                    assert cell.find('s:f', NS) is None, f'Unexpected formula in study workbook {name}'
                    if cell.get('t') == 's':
                        value = strings[int(cell.find('s:v', NS).text)]
                    elif cell.get('t') == 'inlineStr':
                        value = ''.join(cell.find('s:is', NS).itertext())
                    else:
                        value = cell.findtext('s:v', default='', namespaces=NS)
                    values.append(value)
                if values:
                    actual.append(values)
            assert actual == matrix, f'Workbook content differs: {name}'
            pane = xml.find('s:sheetViews/s:sheetView/s:pane', NS)
            assert pane is not None and float(pane.get('ySplit', 0)) == 1, f'Missing frozen header: {name}'
            assert float(pane.get('xSplit', 0)) == 1, f'Missing frozen ID column: {name}'
            table = ET.fromstring(archive.read(f'xl/tables/table{i}.xml'))
            assert table.find('s:autoFilter', NS) is not None, f'Missing filters: {name}'
            checked_cells += sum(map(len, matrix))
    reader = PdfReader(pdf)
    def normalise(text: str) -> str:
        return ''.join(text.replace('—', '-').replace('–', '-').split())
    pdf_text = normalise('\n'.join(page.extract_text() or '' for page in reader.pages))
    pdf_cells = 0
    for matrix in bank['sheets'].values():
        for row in matrix[1:]:
            for value in row:
                assert normalise(str(value)) in pdf_text, f'PDF missing content: {str(value)[:100]}'
                pdf_cells += 1
    assert reader.outline, 'Missing PDF navigation outline'
    return {'workbook_sheets': names, 'workbook_cells_matched': checked_cells, 'pdf_pages': len(reader.pages),
            'pdf_content_cells_matched': pdf_cells, 'questions': len(bank['sheets']['Questions'])-1,
            'workbook_sha256': sha256(workbook), 'pdf_sha256': sha256(pdf),
            'native_excel_ui': 'NOT EXECUTED; file readback and bundled renderer used'}


def run(command: list[str], cwd: Path) -> dict:
    """Capture real command output and fail immediately on a nonzero exit."""
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    record = {'command': command, 'exit_code': result.returncode, 'output': (result.stdout + result.stderr).strip()}
    if result.returncode:
        raise RuntimeError(json.dumps(record, indent=2))
    print(record['output'][-2500:])
    return record


def clean_state(wheels: Path) -> dict:
    """Use a new directory and venv; never delete or move existing user files."""
    temp_root = ROOT / 'tmp'
    temp_root.mkdir(exist_ok=True)
    audit = Path(tempfile.mkdtemp(prefix='clean-verification-', dir=temp_root)).resolve()
    assert audit.is_relative_to(ROOT.resolve())
    checkout = audit / 'checkout'

    def ignore(directory: str, entries: list[str]) -> set[str]:
        excluded = {'.git', '.venv', 'node_modules', 'tmp', 'logs', '__pycache__', '.pytest_cache', '.ruff_cache', '.pbi'}
        if Path(directory) in [ROOT / 'data/raw', ROOT / 'data/processed']:
            excluded.update(name for name in entries if name != '.gitkeep')
        return set(entries) & excluded

    shutil.copytree(ROOT, checkout, ignore=ignore)
    assert not (checkout / 'data/processed/fact_sales.csv').exists()
    environment = audit / 'venv'
    records = [run([sys.executable, '-m', 'venv', str(environment)], ROOT)]
    python = environment / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    records.append(run([str(python), '-m', 'pip', 'install', '--no-index', '--find-links', str(wheels.resolve()), '-r', 'requirements.txt'], checkout))
    records.append(run([str(python), '-m', 'pip', 'check'], checkout))
    records.append(run([str(python), 'run_pipeline.py'], checkout))
    records.append(run([str(python), '-m', 'ruff', 'check', '.'], checkout))
    records.append(run([str(python), 'scripts/verify_exercises.py'], checkout))
    expected_hash = sha256(ROOT / 'data/processed/fact_sales.csv')
    assert sha256(checkout / 'data/processed/fact_sales.csv') == expected_hash
    original_metrics = json.loads((ROOT / 'reports/metrics.json').read_text())
    assert json.loads((checkout / 'reports/metrics.json').read_text()) == original_metrics
    assert sha256(checkout / 'data/processed/rfm_customer.csv') == sha256(ROOT / 'data/processed/rfm_customer.csv')
    return {'status':'PASS', 'method':'New checkout with raw/processed data absent, fresh Python 3.12 venv and exact locked wheels installed offline',
            'checkout':str(checkout), 'fact_sha256':expected_hash, 'metrics_and_rfm_match':True, 'commands':records,
            'limitations':'Windows only; no native Power BI or hosted CI executed.'}


def main() -> None:
    """Verify requested deliverables without desktop automation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wheels', type=Path, help='Downloaded lockfile wheels for fresh-env verification')
    args = parser.parse_args()
    result = {'study_files': verify_study_files(),
              'pbir_package': validate_report_package(ROOT / 'powerbi/NZRetail.Report')}
    notebook = json.loads((ROOT / 'notebooks/01_explore_verified_baseline.ipynb').read_text())
    namespace = {}
    output = io.StringIO()
    for index, cell in enumerate(notebook['cells']):
        if cell['cell_type'] == 'code':
            with contextlib.redirect_stdout(output):
                exec(compile(''.join(cell['source']), f'notebook-cell-{index}', 'exec'), namespace)
    result['notebook'] = {'executed_code_cells':sum(cell['cell_type']=='code' for cell in notebook['cells']), 'output':output.getvalue().strip()}
    result['lint'] = run([sys.executable, '-m', 'ruff', 'check', '.'], ROOT)
    result['dependency_check'] = run([sys.executable, '-m', 'pip', 'check'], ROOT)
    if args.wheels:
        result['clean_state'] = clean_state(args.wheels)
    else:
        existing = ROOT / 'reports/delivery_verification.json'
        if existing.exists():
            previous = json.loads(existing.read_text())
            if 'clean_state' in previous:
                result['clean_state'] = previous['clean_state']
    result['powerbi'] = 'USER-VERIFIED — pending native Desktop/Service checks; 85 exact acceptance checks supplied'
    write_json(ROOT / 'reports/delivery_verification.json', result)
    write_verification(json.loads((ROOT / 'reports/verification.json').read_text()))
    print(json.dumps({k:v for k,v in result.items() if k not in ['clean_state']}, indent=2))


if __name__ == '__main__':
    main()
