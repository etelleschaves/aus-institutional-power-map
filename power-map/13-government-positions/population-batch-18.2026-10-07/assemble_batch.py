"""Append four approved source descriptions without rewriting inherited rows.

Only stdout output is supported; this builder never writes files or contacts a
database. Claim-level acceptance belongs to the separate review ledger.
"""
import argparse
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'population-batch-17.2026-10-07'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def build(additions=None):
    data = copy.deepcopy(read(PARENT / 'catalog.json'))
    overlay = read(HERE / 'shadow-additions.json') if additions is None else additions
    data['positions'].extend(copy.deepcopy(overlay['positions']))
    target = next(c for c in data['coverage'] if (c['jurisdiction_id'],c['domain'])==('AU','legislature'))
    target['record_ids'].extend(p['id'] for p in overlay['positions'])
    # Every new description reuses the already linked frozen February source.
    target['source_ids'] = list(dict.fromkeys(target['source_ids'] + [
        e['source_id'] for p in overlay['positions'] for e in p['evidence']]))
    return data


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--length', action='store_true')
    p.add_argument('--slice')
    args = p.parse_args()
    content = json.dumps(build(),indent=2,ensure_ascii=False)+'\n'
    if args.length:
        print(len(content))
    elif args.slice:
        start,end=map(int,args.slice.split(':'));print(content[start:end],end='')
    else:
        print(content,end='')
