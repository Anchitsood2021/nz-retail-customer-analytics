"""Package the reviewed repository and ready-to-use data without local caches."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.utils import ROOT, sha256, write_json


def main() -> None:
    """Create a reproducible file-order ZIP plus an independently readable manifest."""
    evidence = ROOT / 'reports/delivery_verification.json'
    if not evidence.exists():
        raise RuntimeError('Run final delivery verification before packaging.')
    verified = json.loads(evidence.read_text())
    if verified.get('clean_state', {}).get('status') != 'PASS':
        raise RuntimeError('A passing clean-state verification is required.')
    if verified['clean_state']['fact_sha256'] != sha256(ROOT / 'data/processed/fact_sales.csv'):
        raise RuntimeError('The fact changed after clean-state verification. Re-run verification.')
    for filename, key in [('Project_1_Interview_Bank.xlsx', 'workbook_sha256'), ('Project_1_Interview_Guide.pdf', 'pdf_sha256')]:
        if verified['study_files'][key] != sha256(ROOT / 'outputs/project1' / filename):
            raise RuntimeError('A study file changed after readback verification. Re-run verification.')
    forbidden = {'.git', '.venv', 'node_modules', 'tmp', 'logs', '__pycache__', '.pytest_cache', '.ruff_cache', '.pbi'}
    files = []
    for path in ROOT.rglob('*'):
        relative = path.relative_to(ROOT)
        if any(part in forbidden for part in relative.parts) or not path.is_file():
            continue
        if path.name == '.env' or path.name.endswith(('.inspect.ndjson', '.duckdb.wal')) or 'research' in relative.parts:
            continue
        files.append(path)
    files.sort(key=lambda path:path.relative_to(ROOT).as_posix())
    output = ROOT.parent / 'nz-retail-customer-analytics.zip'
    manifest = [{'path':path.relative_to(ROOT).as_posix(), 'bytes':path.stat().st_size, 'sha256':sha256(path)} for path in files]
    with ZipFile(output, 'w', compression=ZIP_DEFLATED, compresslevel=8) as archive:
        for path in files:
            info = ZipInfo(ROOT.name + '/' + path.relative_to(ROOT).as_posix(), date_time=(2026,11,30,0,0,0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(files)
    write_json(ROOT.parent / 'nz-retail-customer-analytics.manifest.json', {'files':manifest, 'zip_sha256':sha256(output), 'zip_bytes':output.stat().st_size})
    print(f'Packaged {len(files)} files; {output.stat().st_size:,} bytes; SHA256 {sha256(output)}')


if __name__ == '__main__':
    main()
