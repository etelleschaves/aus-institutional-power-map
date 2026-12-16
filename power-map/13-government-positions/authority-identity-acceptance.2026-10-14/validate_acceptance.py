"""Validate additive research acceptance, without applying a catalogue/identity change."""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = HERE.parent / 'authority-identity-review.2026-10-14'
spec = importlib.util.spec_from_file_location('review_checks', REVIEW / 'validate_review.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
read, digest, pointer = checks.read, checks.digest, checks.pointer


def checked_ref(ref, errors):
    path = ROOT / ref['path']
    if not path.is_file() or digest(path) != ref['sha256']:
        errors.append(f"Reference hash mismatch: {ref['path']}")
    return path


def validate_ledger(ledger, approval):
    errors = []
    expected_index = read(checked_ref(approval['approved_review_index'], errors))
    expected = {r['decision_id']: r for r in expected_index['rows']}
    ids = [r['decision_id'] for r in ledger['rows']]
    if len(ids) != len(set(ids)) or set(ids) != set(expected) or set(ids) != set(approval['approved_decision_ids']):
        errors.append('Decision coverage mismatch')
    if approval['approval_actor'] != 'user' or ledger['approval_actor'] != 'user':
        errors.append('Wrong approval actor')
    if approval['user_instruction'] != 'Bounded research dispositions accepted' or ledger['user_instruction'] != approval['user_instruction']:
        errors.append('User instruction mismatch')
    if set(approval['revised_decision_ids']) != {'AL2', 'NT4', 'PA3', 'PA4'}:
        errors.append('Revision coverage mismatch')
    holds = read(checked_ref(approval['prior_holds_ref'], errors))['retained_holds']
    if approval['retained_holds'] != holds or ledger['retained_global_holds'] != holds:
        errors.append('Global holds changed')
    for row in ledger['rows']:
        path = checked_ref(row['review_ref'], errors)
        target = pointer(read(path), row['review_ref']['pointer'])
        original = expected.get(row['decision_id'])
        if original is None:
            continue
        if path != REVIEW / original['path'] or row['review_ref']['pointer'] != original['pointer'] or target['decision_id'] != row['decision_id']:
            errors.append('Review binding mismatch')
        if row['accepted_scope'] != target['proposed_scope']:
            errors.append('Accepted scope drift')
        if row['retained_unresolved'] != target['unresolved']:
            errors.append('Unresolved questions changed')
        if row['scope_change'] != original['scope_change']:
            errors.append('Scope version mismatch')
        if row['status'] != 'accepted_bounded_research' or row['user_decision'] != 'accepted' or row['approval_actor'] != 'user':
            errors.append('Incorrect acceptance status')
        if any(row[k] is not False for k in ('catalogue_applied', 'canonical_applied', 'continuity_queue_applied')) or row['holds_released']:
            errors.append('Application boundary crossed')
        if target['user_decision'] is not None or target['applied'] is not False:
            errors.append('Frozen review status changed')
    return errors


def validate():
    approval, ledger = read(HERE / 'approval.json'), read(HERE / 'acceptance-ledger.json')
    errors = validate_ledger(ledger, approval)
    checked_ref(approval['approved_decision_sheet'], errors)
    baseline = read(checked_ref(approval['preservation']['baseline_ref'], errors))
    receipt_ref = approval['preservation']['review_receipt_ref']
    receipt = read(checked_ref(receipt_ref, errors))
    protected = {r['path']: r for r in baseline['prior_package_files'] + receipt['artifacts'] + [receipt_ref]}
    for ref in list(protected.values()) + baseline['canonical_release_components']:
        checked_ref(ref, errors)
    nav = approval['preservation']['navigation_before']
    if nav != baseline['navigation_before']:
        errors.append('Navigation before-state mismatch')
    if digest(ROOT / nav['path']) != approval['preservation']['navigation_after_sha256']:
        errors.append('Navigation after-state mismatch')
    for md in HERE.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)', md.read_text()):
            if '://' not in link and not link.startswith('#') and not (md.parent / link.split('#')[0]).exists():
                errors.append(f'Missing local link: {link}')
    return {'status': 'pass' if not errors else 'fail', 'errors': errors,
            'accepted_research_dispositions': len(ledger['rows']),
            'revised_scopes_included': approval['revised_decision_ids'],
            'retained_global_holds': len(approval['retained_holds']),
            'protected_prior_files_verified': len(protected),
            'canonical_components_verified': len(baseline['canonical_release_components']),
            'navigation_update': 'separately hash-bound',
            'catalogue_or_canonical_applications': 0,
            'scope': 'Acceptance recording, exact scope/gap equality and preservation; not new evidence or legal-truth verification.'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result['errors']))
