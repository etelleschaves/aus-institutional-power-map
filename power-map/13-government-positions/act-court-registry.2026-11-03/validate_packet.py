"""Read-only research integrity checks; does not verify legal truth."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(name):
    return json.loads((HERE / name).read_text())


def validate():
    errors = []
    baseline = read('preservation-baseline.json')
    for item in baseline['files']:
        p = ROOT / item['path']
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != item['sha256']:
            errors.append('Preservation drift: ' + item['path'])
    sources = read('sources.json')['sources']
    source_ids = {s['id'] for s in sources}
    if len(source_ids) != len(sources):
        errors.append('Duplicate source IDs')
    findings = read('findings.json')
    rows = findings['findings']
    if {r['id'] for r in rows} != {'ACT1', 'ACT2', 'ACT3'}:
        errors.append('Unexpected finding set')
    if findings['human_approval'] or findings['independent_review'] or any(findings['changes'].values()):
        errors.append('Unsupported approval, review or mutation claim')
    expected_holds = {'C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652', 'JI1', 'JI2', 'JI3', 'JI4'}
    if set(findings['retained_holds']) != expected_holds:
        errors.append('Hold mismatch')
    gaps = {g['id'] for g in read('gaps.json')['gaps']}
    catalog = json.loads((ROOT / 'power-map/13-government-positions/population-batch-23.2026-10-12/catalog.json').read_text())
    positions = {p['id'] for p in catalog['positions']}
    for row in rows:
        if row['review_status'] != 'proposed' or not row['alternatives'] or not row['limitations']:
            errors.append('Missing proposed status, alternatives or limits: ' + row['id'])
        if not set(row['position_ids']) <= positions or not set(row['gap_ids']) <= gaps:
            errors.append('Unresolved position or gap: ' + row['id'])
    for row in rows + findings['qualifications']:
        for e in row['evidence']:
            if e['source_id'] not in source_ids or not e['locator']:
                errors.append('Unresolved evidence: ' + row['id'])
    chain = read('authority-chain.json')
    exercise = next(s for s in chain['stages'] if s['stage'] == 'public_exercise')
    if exercise['mode'] != 'unresolved' or exercise['matched_record'] is not None or chain['exercise_date'] is not None or chain['canonical_edge_created']:
        errors.append('Unsupported exercise or canonical claim')
    for s in sources:
        if s['archive_status'] != 'reference_only' or s['local_snapshot'] is not None or s['sha256'] is not None:
            errors.append('Unsupported source archive claim: ' + s['id'])
        a, b = s['edition_effective_from'], s['edition_effective_to']
        if a and b and a > b:
            errors.append('Inverted source interval: ' + s['id'])
    for p in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', p.read_text()):
            if not target.startswith('https://') and not (p.parent / target.split('#')[0]).exists():
                errors.append('Missing local link: ' + target)
    return {'ok': not errors, 'errors': errors, 'protected_files': len(baseline['files']), 'findings': len(rows), 'sources': len(sources), 'gaps': len(gaps), 'catalogue_positions': len(positions), 'scope': 'Integrity and explicit boundary checks, not substantive legal verification'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
