"""Read-only research packet integrity checks; no historical-law certification."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    def pin(row):
        path = ROOT / row['path']
        check(path.is_file() and sha(path) == row['sha256'], 'Hash drift: ' + row['path'])

    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({x['path'] for x in baseline}) == 853, 'Baseline inventory')
    for row in baseline:
        pin(row)
    sources = {s['id']: s for s in read(HERE / 'sources.json')['sources']}
    check(len(sources) == 5, 'Source inventory')
    check(all(s['retrieved_at'] is None and not s['archived'] and not s['visual_review_completed'] for s in sources.values()), 'Capture or visual-review overclaim')
    findings = {f['id']: f for f in read(HERE / 'findings.json')['findings']}
    check(set(findings) == {'FW-F1', 'FW-F2', 'FW-F3'}, 'Finding inventory')
    for finding in findings.values():
        check(bool(finding['qualification']) and set(finding['evidence_ids']) <= set(sources), 'Missing qualification/source')
    for key in ('FW-F1', 'FW-F2'):
        check(findings[key]['status'] == 'qualified_institutional_reporting', 'Report promoted to primary act')
        check('FW-S2' in findings[key]['evidence_ids'], 'Missing inspected reporting source')
    log = read(HERE / 'search-log.json')
    check([e['outcome'] for e in log['access_events']] == ['HTTP 429 Too Many Requests', 'HTTP 403 Forbidden'], 'Access record mismatch')
    check(all(e['retry_count_after_error'] == 0 for e in log['access_events']), 'Retry scope')
    check({e['target'] for e in log['access_events']} == {sources[k]['url'] for k in ('FW-L1', 'FW-L2')}, 'Access target mismatch')
    decisions = read(HERE / 'decisions.json')
    for key in ('authority_ref', 'report_ref', 'findings_ref', 'sources_ref', 'search_ref', 'policy_ref'):
        pin(decisions[key])
    check(decisions['approval_actor'] == 'assistant_acting_under_delegated_authority' and not decisions['individual_user_review'] and not decisions['independent_review'], 'Attribution error')
    check({r['finding_id'] for r in decisions['rows']} == set(findings) and len(decisions['rows']) == 3, 'Decision coverage')
    for row in decisions['rows']:
        check(row['scope'] == findings[row['finding_id']]['qualification'], 'Decision scope drift')
    previous = read(HERE.parent / 'nsw-chief-endpoint-policy-v2.2026-11-03/decisions.json')
    policy = read(ROOT / decisions['policy_ref']['path'])
    check(not decisions['policy_adopted'] and not policy['readiness']['policy_adopted'], 'Policy adoption')
    check(len(policy['release_gates']) == 7 and all(g['status'] == 'not_satisfied_by_this_draft' for g in policy['release_gates']), 'Policy gate drift')
    check(decisions['retained_holds'] == previous['retained_holds'] and decisions['holds_released'] == [], 'Hold drift')
    check(decisions['canonical_ids_allocated'] == [] and not decisions['catalogue_or_canonical_application'], 'Application overreach')
    check(decisions['uploads'] == decisions['external_communications'] == 0, 'External action scope')
    nxt = read(HERE / 'next-step.json')
    check(nxt['status'] == 'feasibility_complete_primary_chain_unresolved' and not nxt['independent_task_started'], 'Readiness scope')
    report = (HERE / 'README.md').read_text()
    for target in re.findall(r'\]\(([^)]+)\)', report):
        if not target.startswith('https://') and target != 'verification.json':
            check((HERE / target).is_file(), 'Broken report link: ' + target)
    receipt = HERE / 'verification.json'
    if receipt.exists():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in pins:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'source_records': len(sources),
            'inspected_sources': 3, 'uninspected_commission_leads': 2,
            'accepted_bounded_research_findings': 2, 'accepted_feasibility_dispositions': 1,
            'primary_chain_complete': False, 'policy_adopted': False,
            'policy_release_gates_unsatisfied': 7, 'retained_holds': decisions['retained_holds'],
            'canonical_catalogue_schema_production_code_queue_or_hold_changes': False,
            'limits': ['Hash and research-structure validation, not independent substantive review',
                       'No historical-law certification, source archive or PDF visual review',
                       'No live database query or application']}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
