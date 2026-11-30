"""Execute the actual interview SQL/Python solution text and save its output."""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import duckdb

from src.utils import ROOT, write_json


def main() -> None:
    """Compare live solutions with explicit baseline controls; DAX stays pending."""
    bank = json.loads((ROOT / 'docs/interview_bank.json').read_text(encoding='utf-8'))
    expected = {
        'SQL01': [(2724822110, 100000)], 'SQL02': [(1077531450, 372310710, 39528)],
        'SQL03': [('At risk', 981), ('Champions', 437), ('Developing', 8028), ('Inactive', 9727), ('Loyal', 113), ('Recent', 714)],
        'SQL04': [(0,)], 'PY01': "{'Return': 8171, 'Sale': 186001}", 'PY02': '12468 16207', 'PY03': '369295424', 'PY04': '34.45965'
    }
    database = duckdb.connect(str(ROOT / 'data/processed/retail.duckdb'), read_only=True)
    results = []
    previous_directory = Path.cwd()
    try:
        os.chdir(ROOT)
        for row in bank['sheets']['Live_Coding'][1:]:
            identifier, language = row[:2]
            if language == 'SQL':
                actual = database.execute(row[4]).fetchall()
            elif language == 'Python/pandas':
                output = io.StringIO()
                # Execute only versioned, locally authored teaching snippets, never external/user code.
                with contextlib.redirect_stdout(output):
                    exec(compile(row[4], f'interview:{identifier}', 'exec'), {})
                actual = output.getvalue().strip()
            else:
                results.append({'id': identifier, 'status': 'USER-VERIFIED — pending native DAX execution', 'expected': row[5]})
                continue
            assert actual == expected[identifier], (identifier, actual, expected[identifier])
            results.append({'id': identifier, 'status': 'PASS', 'actual': actual})
    finally:
        os.chdir(previous_directory)
        database.close()
    write_json(ROOT / 'reports/exercise_verification.json', results)
    print('8 SQL/Python interview solutions executed and matched; 4 DAX exercises USER-VERIFIED pending.')


if __name__ == '__main__':
    main()
