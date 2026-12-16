"""Read-only proposal, contract and preservation checks; no database writes."""
import copy
import hashlib
import json
import re
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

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
    check(len(baseline) == len({x['path'] for x in baseline}) == 804, 'Baseline inventory')
    for row in baseline:
        pin(row)
    inputs = read(HERE / 'inputs.json')
    refs = inputs['local_inputs']
    for row in refs.values():
        pin(row)
    release = read(ROOT / refs['release']['path'])
    for row in release['components']:
        pin({'path': 'power-map/' + row['path'], 'sha256': row['sha256']})
    accepted = read(ROOT / refs['acceptance']['path'])['rows'][0]
    check(accepted == inputs['accepted_scope_snapshot'], 'Accepted-scope snapshot drift')
    check(accepted['decision_id'] == 'LCF1' and accepted['status'] == 'accepted_bounded_research', 'Wrong acceptance')
    check(read(ROOT / refs['study']['path'])['sources'] == inputs['inherited_sources'], 'Inherited source limit drift')
    proposal = read(HERE / 'proposal.json')
    for key in ['target_ref', 'accepted_basis_ref', 'study_ref']:
        pin(proposal[key])
    cat = read(ROOT / refs['catalogue']['path'])
    idx = int(proposal['target_ref']['pointer'].split('/')[-1])
    before, after = proposal['before'], proposal['proposed_after']
    check(cat['positions'][idx] == before and before['id'] == 'gpo-0318' and before['body_id'] == 'gpb-0160', 'Wrong target row')
    changed = [k for k in set(before) | set(after) if before.get(k) != after.get(k)]
    check(changed == ['limitations'], 'Change exceeds one field')
    check(before['limitations'] == proposal['precondition_value'] and after['limitations'] == proposal['replacement_value'], 'Field precondition/replacement mismatch')
    check(proposal['accepted_basis_scope'] == accepted['accepted_scope'], 'Acceptance scope broadened')
    check(not proposal['application_authorized'] and not proposal['applied'] and proposal['canonical_entity_ids_assigned'] == [], 'Application/ID creation')
    check(after['canonical_entity_id'] is None and after['valid_from'] is None and after['valid_to'] is None and after['review_status'] == 'unreviewed', 'Identity/time/review promotion')
    schema = read(ROOT / refs['catalogue_schema']['path'])
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    candidate = copy.deepcopy(cat)
    candidate['positions'][idx] = after
    for label, value in [('frozen catalogue', cat), ('in-memory proposed successor', candidate)]:
        errors.extend(label + ': ' + e.message for e in validator.iter_errors(value))
    readiness = read(HERE / 'readiness.json')
    vocab = read(ROOT / refs['vocabulary']['path'])
    pred = next(p for p in vocab['predicates'] if p['name'] == 'SUCCEEDS')
    check(pred == readiness['predicate_contract'] and 'office' in pred['subject_types'] and 'office' in pred['object_types'], 'Predicate mismatch')
    check('SUCCEEDS' in read(ROOT / refs['relationship_schema']['path'])['properties']['predicate']['enum'], 'Relationship schema mismatch')
    snap = read(ROOT / refs['export']['path'])
    screen = readiness['endpoint_screen']
    check(screen['snapshot_date'] == snap['snapshot_date'] and not screen['live_database_checked'], 'Snapshot scope')
    matches = []
    for table, count in screen['tables_checked'].items():
        rows = snap['tables'][table]
        check(count == len(rows), 'Table count mismatch: ' + table)
        for i, row in enumerate(rows):
            if any(t in json.dumps(row, ensure_ascii=False).lower() for t in screen['terms']):
                matches.append({'table': table, 'index': i, 'row': row})
    check(matches == screen['matches'] == [], 'Endpoint screen changed')
    cs = readiness['catalogue_screen']
    check(cs['nsw_chief_magistrate_title_matches'] == [r['id'] for r in cat['positions'] if r['jurisdiction_id'] == 'NSW' and 'chief magistrate' in r['title'].lower()] == [], 'Predecessor screen drift')
    other = [{'id': r['id'], 'body_id': r['body_id']} for r in cat['positions'] if r['jurisdiction_id'] == 'NSW' and 'chief judge' in r['title'].lower() and r['id'] != 'gpo-0318']
    check(other == cs['other_nsw_chief_judge_candidates'] and len(other) == 2, 'Other court screen drift')
    check(not readiness['full_canonical_application_ready'] and readiness['candidate']['subject_canonical_id'] is None and readiness['candidate']['object_canonical_id'] is None, 'Unresolved endpoints promoted')
    check(not readiness['candidate']['date_claim']['populate_operational_validity'], 'Temporal boundary drift')
    queue = read(ROOT / refs['continuity_queue']['path'])
    check(queue['proposals'] == [], 'Existing continuity queue changed')
    props = read(ROOT / refs['continuity_schema']['path'])['properties']['proposals']['items']['properties']
    check('related-successor' in props['recommended_identity_outcome']['enum'] and props['reviewer_identity_outcome']['type'] == 'null' and props['review']['properties']['state']['const'] == 'unreviewed', 'Sidecar acceptance boundary')
    dec = read(HERE / 'decisions.json')
    for key in ['authority_ref', 'research_ref', 'proposal_ref', 'readiness_ref', 'inputs_ref']:
        pin(dec[key])
    previous = read(HERE.parent / 'qld-health-delegation-feasibility.2026-11-03/decisions.json')
    check(dec['retained_holds'] == previous['retained_holds'] and dec['holds_released'] == [], 'Hold drift')
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Review attribution')
    check(not dec['catalogue_or_canonical_application'] and dec['uploads'] == dec['external_communications'] == 0, 'Scope drift')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        check(target == 'verification.json' or (HERE / target).is_file(), 'Broken report link: ' + target)
    receipt = HERE / 'verification.json'
    if receipt.exists():
        recorded = read(receipt)['packet_files']
        check({r['path'] for r in recorded} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in recorded:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'release_components_checked': len(release['components']),
            'catalogue_positions': len(cat['positions']), 'proposed_row_fields_changed': changed,
            'frozen_and_in_memory_catalogue_schema_checks': 2, 'canonical_screen_candidates': len(matches),
            'canonical_application_ready': False, 'retained_holds': dec['retained_holds'],
            'catalogue_canonical_queue_or_hold_changes': False, 'remote_retrievals': 0,
            'limitations': ['Local integrity and contract checks only; no independent legal review',
                           'Saved snapshot discovery screen is not identity resolution or live database reconciliation',
                           'No source archival, new visual inspection or current-law verification',
                           'Proposal accepted for research only; no application authorization']}

if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
