"""Deterministic append-only catalogue assembly. Writes JSON to stdout only."""
import argparse
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'population-batch-16.2026-10-07'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def build(overlay=None):
    data = copy.deepcopy(read(PARENT / 'catalog.json'))
    additions = read(HERE / 'shadow-overlay.json') if overlay is None else overlay
    for key in ('role_types', 'bodies', 'sources', 'positions'):
        data[key].extend(copy.deepcopy(additions[key]))
    cell = next(c for c in data['coverage'] if c['jurisdiction_id'] == 'AU' and c['domain'] == 'legislature')
    cell['record_ids'].extend(p['id'] for p in additions['positions'])
    cell['source_ids'] = list(dict.fromkeys(cell['source_ids'] + [
        e['source_id'] for p in additions['positions'] for e in p['evidence']]))
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--length', action='store_true')
    parser.add_argument('--slice')
    args = parser.parse_args()
    rendered = json.dumps(build(), indent=2, ensure_ascii=False) + '\n'
    if args.length:
        print(len(rendered))
    elif args.slice:
        start, end = (int(v) for v in args.slice.split(':'))
        print(rendered[start:end], end='')
    else:
        print(rendered, end='')
