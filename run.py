"""Rebuild the local database, CSVs and demo, then check against the Power BI extract."""
from pathlib import Path
from runpy import run_path

root = Path(__file__).resolve().parent
for folder in ['output','docs']:
    (root / folder).mkdir(exist_ok=True)
for script in ['extract.py','build.py','snapshot.py','verify.py']:
    print('Running', script,flush=True)
    run_path(str(root / script),run_name='__main__')
