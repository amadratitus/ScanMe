"""CSV/JSON batch input and payload-free status reports."""
import csv
import json
from pathlib import Path


def load(path):
    path = Path(path)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        if path.suffix.lower() == '.csv':
            reader = csv.DictReader(stream)
            if not reader.fieldnames or set(reader.fieldnames) != {'name', 'type', 'data'} or len(reader.fieldnames) != 3:
                raise ValueError('CSV requires name,type,data columns.')
            rows = list(reader)
        elif path.suffix.lower() == '.json':
            rows = json.load(stream)
        else:
            raise ValueError('Batch input must be CSV or JSON.')
    if not isinstance(rows, list) or not rows:
        raise ValueError('Batch must contain a non-empty list of rows.')
    return rows


def run(rows, generate_row, report, overwrite=False):
    report = Path(report)
    report.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    results = []
    with report.open('w' if overwrite else 'x', encoding='utf-8') as stream:
        for index, row in enumerate(rows, 1):
            try:
                if not isinstance(row, dict) or set(row) != {'name', 'type', 'data'} or not all(isinstance(v, str) for v in row.values()):
                    raise ValueError('Invalid row.')
                name = row['name'].casefold()
                if name in seen:
                    raise ValueError('Duplicate name.')
                seen.add(name)
                generate_row(row)
                results.append({'row': index, 'status': 'ok'})
            except Exception as exc:
                # Never include payloads or exception messages in reports.
                results.append({'row': index, 'status': 'failed', 'error': type(exc).__name__})
        json.dump(results, stream, indent=2)
        stream.write('\n')
    return results
