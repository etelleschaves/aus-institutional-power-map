"""Validate research-draft completeness and preservation; no implementation test."""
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
    def pin(row):
        p = ROOT / row['path']
        check(p.is_file() and sha(p) == row['sha256'], 'Pin drift: ' + row['path'])
    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({r['path'] for r in baseline}) == 844, 'Baseline inventory')
    for row in baseline:
        pin(row)
    policy = read(HERE / 'policy-draft.json')
    refs = policy['input_refs']
    for row in refs.values():
        pin(row)
    pin(policy['supersedes_for_evaluation_only'])
    original = read(ROOT / refs['original_draft']['path'])
    check(not original['adopted'] and original['status'] == 'research_only_proposed_not_adopted', 'Original draft altered')
    check(policy['id'] == 'NSW-EP-B' and policy['revision'] == 2 and policy['status'] == 'research_only_revised_draft_not_adopted', 'Successor identity/status')
    scope = policy['scope']
    check(scope['maximum_office_endpoints'] == len(scope['endpoints']) == 2 and scope['maximum_relationships'] == 1, 'Scope expanded')
    check(scope['entity_type'] == 'office' and scope['predicate'] == 'SUCCEEDS' and scope['direction'] == 'successor_to_predecessor', 'Type/direction mismatch')
    check(scope['court'] == 'Local Court of New South Wales' and scope['jurisdiction'] == 'AU-NSW', 'Wrong institution')
    check([x['role'] for x in scope['endpoints']] == ['predecessor', 'successor'] and all(x['canonical_id'] is None for x in scope['endpoints']), 'Endpoint/ID scope')
    controls = {c['id']: c for c in policy['controls']}
    gates = {g['id']: g for g in policy['release_gates']}
    check(len(controls) == 8 and set(controls) == {f'C{i}' for i in range(1, 9)}, 'Control inventory')
    check(len(gates) == 7 and all(g['status'] == 'not_satisfied_by_this_draft' for g in gates.values()), 'Release gate promoted')
    questions = policy['unresolved_questions']
    check(len(questions) == 6 and all(set(q['blocking_gates']) <= set(gates) for q in questions), 'Unresolved questions/gates')
    report = (HERE / 'README.md').read_text()
    for c in controls.values():
        check(c['requirement'] in report, 'Report/control text mismatch: ' + c['id'])
    ready = policy['readiness']
    check(ready['governance_decision_ready'] and not any(ready[k] for k in ['endpoint_adjudication_ready', 'implementation_release_ready', 'application_ready', 'policy_adopted']), 'Readiness overclaim')
    check(policy['canonical_ids_allocated'] == [] and not policy['production_code_changed'], 'ID/code change')
    anchors = {a['id'] for a in read(ROOT / refs['anchors']['path'])['anchors']}
    check(set(policy['anchor_inventory']) == anchors and len(anchors) == 13, 'Anchor coverage')
    findings = {f['id'] for f in read(ROOT / refs['assessment']['path'])['findings']}
    trace = read(HERE / 'traceability.json')
    for key in ['assessment_ref', 'policy_ref', 'anchors_ref']:
        pin(trace[key])
    check({r['finding_id'] for r in trace['rows']} == findings and len(trace['rows']) == len(findings) == 8, 'Assessment coverage')
    for row in trace['rows']:
        check(set(row['control_ids']) <= set(controls) and set(row['anchor_ids']) <= anchors and set(row['remaining_gate_ids']) <= set(gates), 'Invalid traceability link')
    examples = read(HERE / 'worked-examples.json')
    pin(examples['inherited_cases_ref'])
    pin(examples['policy_ref'])
    check(examples['kind'] == 'analytical_counterexamples_not_runtime_tests' and not examples['runtime_tests_executed'], 'Runtime-test overclaim')
    check(len(examples['cases']) == len({c['id'] for c in examples['cases']}) == 12, 'Example inventory')
    old = {c['id']: c for c in read(ROOT / refs['prior_cases']['path'])['cases']}
    for case in examples['cases']:
        check(set(case['control_ids']) <= set(controls) and set(case['finding_ids']) <= findings and not case['application_authorized_by_example'], 'Example scope')
        if case['id'] in old:
            check(all(case[k] == v for k, v in old[case['id']].items()), 'Inherited example changed')
    dec = read(HERE / 'decisions.json')
    for key in ['authority_ref', 'report_ref', 'policy_ref', 'traceability_ref', 'examples_ref']:
        pin(dec[key])
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Review attribution')
    check(not any(dec[k] for k in ['policy_adopted', 'implementation_authorized', 'application_authorized']) and dec['canonical_ids_allocated'] == [], 'Adoption/application promotion')
    prior = read(HERE.parent / 'nsw-chief-anchor-inventory.2026-11-03/decisions.json')
    check(dec['retained_holds'] == prior['retained_holds'] and dec['holds_released'] == [], 'Hold drift')
    check(dec['remote_requests'] == dec['uploads'] == dec['external_communications'] == 0, 'External action scope')
    nxt = read(HERE / 'next-step.json')
    pin(nxt['exact_artifact'])
    check(nxt['status'] == 'governance_choice_ready_no_adoption' and not nxt['research_review_requires_additional_user_confirmation'], 'Next-gate scope')
    for target in re.findall(r'\]\(([^)]+)\)', report):
        check(target == 'verification.json' or (HERE / target).is_file(), 'Broken report link')
    receipt = HERE / 'verification.json'
    if receipt.exists():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in pins:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'assessment_findings_covered': len(findings),
            'controls': len(controls), 'release_gates': len(gates), 'unresolved_questions': len(questions),
            'worked_examples': len(examples['cases']), 'anchor_units_referenced': len(anchors),
            'policy_sha256': sha(HERE / 'policy-draft.json'),
            'decision_ready_for': 'Conditional policy governance choice only',
            'policy_adopted': False, 'implementation_or_application_ready': False,
            'canonical_ids_allocated': 0, 'retained_holds': dec['retained_holds'],
            'canonical_catalogue_schema_code_queue_or_hold_changes': False,
            'remote_requests': 0, 'limits': ['Structural completeness and integrity; not independent review',
            'Analytical examples, not runtime tests or implemented enforcement',
            'Policy recommendation is not adoption, endpoint approval, implementation authorization or application confirmation']}

if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
