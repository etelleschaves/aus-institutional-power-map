"""Read-only integrity and proposal-boundary validation, not policy adoption."""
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
    def check(ok, msg):
        if not ok:
            errors.append(msg)
    def pin(r):
        p = ROOT / r['path']
        check(p.is_file() and sha(p) == r['sha256'], 'Pin drift: ' + r['path'])
    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({r['path'] for r in baseline}) == 816, 'Protected inventory')
    for r in baseline:
        pin(r)
    inputs = read(HERE / 'inputs.json')
    refs = inputs['local_inputs']
    for r in refs.values():
        pin(r)
    check(inputs['accepted_lcf1_snapshot'] == read(ROOT / refs['accepted_lcf1']['path'])['rows'][0], 'LCF1 snapshot drift')
    check(not inputs['code_executed_for_application'], 'Unexpected execution claim')
    sources = read(HERE / 'sources-and-candidates.json')
    by_id = {r['id']: r for r in sources['sources']}
    check(len(by_id) == 5 and len(sources['candidates']) == 5, 'Source/candidate inventory')
    for r in sources['sources']:
        check(r['observed_on'] == '2026-11-03' and r['retrieved_at'] is None and not r['archived'], 'Unsupported provenance')
    check(by_id['NSW-ID-S1']['displayed_extract_date'] == '2026-11-03' and by_id['NSW-ID-S2']['displayed_extract_date'] == '2025-07-16', 'Temporal distinction lost')
    check(sources['usable_office_identifier_count'] == 0 and not any(c['accepted_for_endpoint'] for c in sources['candidates']), 'Identifier promoted')
    for c in sources['candidates']:
        check(set(c['source_ids']) <= set(by_id), 'Unknown source reference')
    log = read(HERE / 'search-log.json')
    check(len(log['queries']) == 10 and log['no_jacs_request'] and log['no_qld_chain_research'], 'Search boundary drift')
    blocked = log['blocked_action']
    check(blocked['target'] == by_id['NSW-ID-S5']['url'] and by_id['NSW-ID-S5']['http_status'] == 403, 'Blocked target mismatch')
    check(blocked['outcome'] == 'denied_by_source_http_403' and not any(blocked[k] for k in ['automatic_approval_rejection', 'retry_performed', 'alternate_route_attempted', 'content_saved']), 'Access outcome drift')
    snapshot = read(ROOT / refs['snapshot']['path'])['tables']
    screen = log['saved_snapshot_abn_screen']
    hits = [r for r in snapshot['external_identifiers'] if r['system'].lower() == screen['system'] and r['normalized_value'] == screen['normalized_value']]
    check(hits == screen['matches'] == [], 'Saved ABN screen changed')
    draft = read(HERE / 'endpoint-policy-draft.json')
    for k in ['authority_for_preparation', 'baseline_rule_ref', 'accepted_comparison_ref']:
        pin(draft[k])
    check(draft['id'] == 'NSW-EP-B' and draft['status'] == 'research_only_proposed_not_adopted', 'Policy status')
    check(not draft['adopted'] and not draft['application_authorized'] and draft['canonical_ids_allocated'] == [], 'Policy/ID/application promotion')
    scope = draft['scope']
    check(scope['maximum_office_endpoints'] == len(scope['endpoints']) == 2 and scope['maximum_relationships'] == 1, 'Draft scope expanded')
    check(scope['endpoint_types'] == ['office'] and scope['predicate'] == 'SUCCEEDS' and scope['direction'] == 'successor_to_predecessor', 'Typed direction drift')
    check(all(r['canonical_id'] is None for r in scope['endpoints']), 'ID allocated')
    check([r['research_key'] for r in scope['endpoints']] == ['predecessor', 'successor'], 'Endpoint inventory')
    check(len(draft['safeguards']) == len({r['id'] for r in draft['safeguards']}) == 10, 'Safeguard inventory')
    check({r['id'] for r in draft['alternatives']} == {'NSW-EP-A', 'NSW-EP-B'}, 'Alternatives incomplete')
    dec = read(HERE / 'decisions.json')
    for k in ['authority_ref', 'report_ref', 'inputs_ref', 'source_ref', 'search_ref', 'draft_ref']:
        pin(dec[k])
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Review attribution')
    check(not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'] and dec['uploads'] == dec['external_communications'] == 0, 'Scope violation')
    prev = read(HERE.parent / 'nsw-chief-succession-readiness.2026-11-03/decisions.json')
    check(dec['retained_holds'] == prev['retained_holds'] and dec['holds_released'] == [], 'Hold drift')
    nxt = read(HERE / 'next-step.json')
    pin(nxt['draft_ref'])
    check(nxt['status'] == 'policy_evaluation_decision_pending', 'Next decision bypassed')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        check(target.startswith('https://') or target == 'verification.json' or (HERE / target).is_file(), 'Broken report link')
    receipt = HERE / 'verification.json'
    if receipt.exists():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for r in pins:
            pin(r)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'identifier_candidates_assessed': len(sources['candidates']),
            'trustworthy_office_identifiers_established': 0, 'policy_draft_adopted': False,
            'canonical_ids_allocated': 0, 'retained_holds': dec['retained_holds'],
            'canonical_catalogue_schema_code_queue_or_hold_changes': False,
            'blocked_source': blocked, 'limits': ['Bounded search, not proof of identifier nonexistence',
            'No live database or application-path tests', 'Reference-only external evidence; no raw capture or fresh legal verification',
            'Policy alternative prepared and reviewed for evaluation only']}

if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
