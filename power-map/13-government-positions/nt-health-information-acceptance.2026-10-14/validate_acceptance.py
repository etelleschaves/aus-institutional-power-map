"""Check two research acceptances and preservation; no identity application."""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = HERE.parent / 'nt-health-information-identity.2026-10-14'
spec = importlib.util.spec_from_file_location('study_checks', STUDIES / 'validate_studies.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
read, digest, pointer = checks.read, checks.digest, checks.pointer
QUESTIONS = {'NTH1': 'health_commissioner_cross_time_identity',
             'NTI1': 'information_commissioner_cross_time_identity'}
PENDING = {'NTH1': '/recommendation/unresolved/0', 'NTI1': '/gaps/1'}


def checked_ref(ref, errors):
    path = ROOT / ref['path']
    if not path.is_file() or digest(path) != ref['sha256']:
        errors.append(f"Reference hash mismatch: {ref['path']}")
    return path


def validate_ledger(ledger, approval):
    errors = []
    index = read(checked_ref(approval['approved_review_index'], errors))
    expected = {r['decision_id']: r for r in index['rows']}
    ids = [r['decision_id'] for r in ledger['rows']]
    if len(ids) != len(set(ids)) or set(ids) != set(QUESTIONS) or approval['approved_decision_ids'] != ['NTH1', 'NTI1']:
        errors.append('Decision coverage mismatch')
    if approval['approval_actor'] != 'user' or ledger['approval_actor'] != 'user':
        errors.append('Wrong approval actor')
    if approval['user_instruction'] != 'approved' or ledger['user_instruction'] != 'approved':
        errors.append('User instruction mismatch')
    if ledger['transition_date'] != index['transition_date']:
        errors.append('Transition date mismatch')
    if ledger['retained_global_holds'] != index['retained_global_holds'] or approval['retained_global_holds'] != index['retained_global_holds']:
        errors.append('Global holds changed')
    if ledger['resolved_research_comparisons'] != index['retained_nt4_identity_questions'] or ledger['remaining_pending_research_comparisons_in_this_package'] != []:
        errors.append('Research comparisons not resolved exactly')
    for row in ledger['rows']:
        decision_id = row['decision_id']
        if decision_id not in expected:
            continue
        ref = row['study_ref']
        if ref != expected[decision_id]['study_ref']:
            errors.append('Study binding mismatch')
        doc = read(checked_ref(ref, errors))
        try:
            target = pointer(doc, ref['pointer'])
        except (KeyError, IndexError, TypeError, ValueError):
            errors.append('Study binding mismatch')
            continue
        if target.get('decision_id') != decision_id:
            errors.append('Study binding mismatch')
            continue
        if row['accepted_scope'] != target['proposed_scope'] or row['accepted_scope'] != expected[decision_id]['proposed_scope']:
            errors.append('Accepted scope drift')
        if row['source_unresolved_snapshot'] != target['unresolved'] or row['source_gaps_snapshot'] != doc['gaps']:
            errors.append('Source question snapshot changed')
        remaining = target['unresolved'][1:] if decision_id == 'NTH1' else target['unresolved']
        if row['retained_unresolved'] != remaining:
            errors.append('Substantive questions changed')
        resolved = [{'source_pointer': PENDING[decision_id],
                     'source_value': pointer(doc, PENDING[decision_id]),
                     'resolution': 'resolved_by_user_acceptance'}]
        if row['resolved_pending_items'] != resolved:
            errors.append('Approval-only resolution mismatch')
        source_status = {g['id']: ('resolved_by_user_acceptance' if g['id'] == 'NTI-G2' else g['status']) for g in doc['gaps']}
        current = row['gap_dispositions']
        if len(current) != len(source_status) or {g['gap_id']: g['current_status'] for g in current} != source_status:
            errors.append('Gap disposition mismatch')
        if row['reconsideration_trigger'] != target['reconsideration_trigger']:
            errors.append('Reconsideration trigger changed')
        limits = [{'source_id': s['id'], 'limits': s['limits'], 'visual_status': s['visual_status']} for s in doc['sources']]
        if row['retained_source_limits'] != limits:
            errors.append('Source limits changed')
        if row['prior_nt4_acceptance_ref'] != doc['source_references'][1]:
            errors.append('Prior NT4 binding mismatch')
        prior = row['prior_nt4_acceptance_ref']
        if pointer(read(checked_ref(prior, errors)), prior['pointer'])['decision_id'] != 'NT4':
            errors.append('Prior NT4 binding mismatch')
        if (row['status'] != 'accepted_bounded_research_continuity' or row['user_decision'] != 'accepted'
                or row['approval_actor'] != 'user' or row['research_question_status'] != 'resolved_within_accepted_scope'
                or row['research_question'] != QUESTIONS[decision_id]):
            errors.append('Incorrect current acceptance status')
        if any(row[k] is not False for k in ('catalogue_applied', 'canonical_applied', 'continuity_queue_applied')) or row['global_holds_released']:
            errors.append('Application boundary crossed')
        if target['user_decision'] is not None or target['applied'] is not False:
            errors.append('Frozen review status changed')
    for doc in (approval, ledger):
        bounds = doc['boundaries']
        if (any(bounds.get(k) is not False for k in ('catalogue_changed', 'canonical_identity_changed', 'continuity_queue_changed',
                'database_writes', 'source_archive_added', 'outreach', 'mcp_deployed'))
                or bounds.get('holder_records_added') != 0 or bounds.get('global_holds_released') != []):
            errors.append('Application boundary crossed')
    return errors


def validate():
    approval, ledger = read(HERE / 'approval.json'), read(HERE / 'acceptance-ledger.json')
    errors = validate_ledger(ledger, approval)
    checked_ref(approval['approved_decision_sheet'], errors)
    preserved = approval['preservation']
    baseline = read(checked_ref(preserved['baseline_ref'], errors))
    receipt_ref = preserved['review_receipt_ref']
    receipt = read(checked_ref(receipt_ref, errors))
    protected = {r['path']: r for r in baseline['prior_package_files'] + receipt['artifacts'] + [receipt_ref]}
    for ref in list(protected.values()) + baseline['canonical_release_components']:
        checked_ref(ref, errors)
    index = read(ROOT / approval['approved_review_index']['path'])
    nav = preserved['navigation_before']
    if nav != {'path': index['preservation']['navigation_before']['path'], 'sha256': index['preservation']['navigation_after_sha256']}:
        errors.append('Navigation before-state mismatch')
    if digest(ROOT / nav['path']) != preserved['navigation_after_sha256']:
        errors.append('Navigation after-state mismatch')
    for md in HERE.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)', md.read_text()):
            if '://' not in link and not link.startswith('#') and not (md.parent / link.split('#')[0]).exists():
                errors.append(f'Missing local link: {link}')
    return {'status': 'pass' if not errors else 'fail', 'errors': errors,
            'accepted_research_dispositions': len(ledger['rows']), 'resolved_bounded_research_comparisons': len(ledger['resolved_research_comparisons']),
            'retained_global_holds': len(ledger['retained_global_holds']),
            'protected_prior_files_verified': len(protected),
            'canonical_components_verified': len(baseline['canonical_release_components']),
            'navigation_update': 'separately hash-bound', 'catalogue_or_canonical_applications': 0,
            'scope': 'Exact acceptance, approval-only resolutions, retained qualifications and preservation; not new evidence or legal-truth verification.'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result['errors']))
