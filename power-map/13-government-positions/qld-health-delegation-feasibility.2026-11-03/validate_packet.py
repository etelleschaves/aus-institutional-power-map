"""Read-only local integrity and scope checks; no legal or source completeness certification."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def read(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def validate():
    errors = []
    def check(ok, message):
        if not ok:
            errors.append(message)
    def pin(row):
        p = ROOT / row['path']
        check(p.is_file() and sha(p) == row['sha256'], 'Pin drift: ' + row['path'])
    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({r['path'] for r in baseline}) == 796, 'Baseline count/uniqueness')
    for row in baseline:
        pin(row)
    decisions = read(HERE / 'decisions.json')
    for key in ['authority_ref', 'research_ref', 'sources_ref', 'search_ref']:
        pin(decisions[key])
    previous = read(HERE.parent / 'act-register-page-capture.2026-11-03/decisions.json')
    check(decisions['retained_holds'] == previous['retained_holds'] and not decisions['holds_released'], 'Hold drift')
    check(decisions['approval_actor'] == 'assistant_acting_under_delegated_authority', 'Decision attribution')
    check(not decisions['individual_user_review'] and not decisions['independent_review'], 'Invented review')
    check(not decisions['catalogue_or_canonical_application'] and decisions['uploads'] == decisions['external_communications'] == 0, 'Scope drift')
    sources = read(HERE / 'sources.json')['sources']
    ids = {s['id'] for s in sources}
    check(ids == {'QLD-S1', 'QLD-S2', 'QLD-S3', 'QLD-S4'}, 'Source scope')
    for source in sources:
        check(source['url'].startswith('https://') and source['locator'], 'Source provenance missing')
        check(source['retrieved_at'] is None and not source['archived'] and not source['visual_review_completed'], 'Unsupported preservation/review claim')
    check(set(decisions['rows'][0]['evidence_ids']) <= ids, 'Unknown evidence')
    check(decisions['rows'][1]['chain_status'] == 'unresolved', 'Unjustified complete-chain claim')
    log = read(HERE / 'search-log.json')
    check(len(log['queries']) == 20 and len(log['failed_web_opens']) == 3, 'Search coverage drift')
    check('No JACS request or alternate-route attempt' in log['no_actions'], 'JACS boundary missing')
    check(read(HERE / 'next-step.json')['status'] == 'identified_not_started_conditional', 'Next-step scope')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        check(target == 'verification.json' or (HERE / target).is_file(), 'Broken report link: ' + target)
    receipt = HERE / 'verification.json'
    if receipt.exists():
        recorded = read(receipt)['packet_files']
        actual = {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}
        check({r['path'] for r in recorded} == actual, 'Packet inventory drift')
        for row in recorded:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'reference_only_sources': len(sources),
            'chain_status': 'unresolved', 'retained_holds': decisions['retained_holds'],
            'canonical_catalogue_or_hold_changes': False, 'uploads': 0,
            'limits': ['Local integrity/scope check, not independent research review',
                       'No executed grant, event-effective manual or historical legal edition verified',
                       'No PDF visual review or governed source archival',
                       'No live database or backup/restore verification']}

if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
