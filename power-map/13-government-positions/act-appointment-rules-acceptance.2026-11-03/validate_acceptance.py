"""Read-only acceptance scope and preservation checks; no application."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent / 'act-appointment-rules.2026-11-03'
IDS = ['ACT-G2-P1', 'ACT-G2-P2', 'ACT-G2-P3']


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def validate():
    errors = []
    def check(ok, message):
        if not ok:
            errors.append(message)
    def check_pin(p):
        target = ROOT / p['path']
        check(target.is_file() and digest(target) == p['sha256'], 'Pin drift: ' + p['path'])
    pins = read(HERE / 'preservation-baseline.json')['files']
    check(len(pins) == len({p['path'] for p in pins}), 'Duplicate protected paths')
    for p in pins:
        check_pin(p)
    for p in read(STUDY / 'verification.json')['packet_files']:
        check_pin(p)
    spec = importlib.util.spec_from_file_location('act_g2_study', STUDY / 'validate_packet.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    prior = module.validate()
    errors.extend(prior['errors'])
    approval = read(HERE / 'approval.json')
    ledger = read(HERE / 'acceptance-ledger.json')
    study = read(STUDY / 'findings.json')
    gaps = read(STUDY / 'gaps.json')
    review = read(STUDY / 'review.json')
    next_step = read(HERE / 'next-step.json')
    for key in ['approved_study', 'approved_decision_sheet', 'review_assessment', 'evidence_register', 'remaining_gaps']:
        check_pin(approval[key])
    check_pin(ledger['sources_ref'])
    for key in ['handover_basis', 'gap_basis', 'accepted_input']:
        check_pin(next_step[key])
    check(approval['approval_actor'] == ledger['approval_actor'] == 'user', 'Approval actor mismatch')
    check(approval['user_instruction'] == ledger['user_instruction'] == 'Approved.', 'Approval text mismatch')
    check(approval['approved_decision_ids'] == IDS == [r['decision_id'] for r in ledger['rows']], 'Decision IDs mismatch')
    check(len(ledger['rows']) == len(study['proposals']) == 3, 'Unexpected decision count')
    for i, (row, proposal) in enumerate(zip(ledger['rows'], study['proposals'])):
        check_pin(row['study_ref'])
        check(row['study_ref']['pointer'] == f'/proposals/{i}', 'Pointer mismatch')
        check(row['decision_id'] == proposal['id'] and row['accepted_scope'] == proposal['statement'], 'Accepted scope mismatch')
        check(row['accepted_proposal_snapshot'] == proposal, 'Proposal snapshot mismatch')
        check(row['supporting_basis_snapshot'] == [b for b in study['statutory_basis'] if b['id'] in proposal['basis_ids']], 'Basis snapshot mismatch')
        check(row['retained_gap_snapshot'] == [g for g in gaps['gaps'] if g['id'] in proposal['gap_ids']], 'Gap snapshot mismatch')
        check(row['retained_review_limits'] == review['limits'], 'Review limits mismatch')
        check(row['status'] == 'accepted_bounded_research' and row['user_decision'] == 'accepted' and row['approval_actor'] == 'user', 'Acceptance disposition mismatch')
        check(not row['catalogue_applied'] and not row['canonical_applied'], 'Unsupported application')
    check(ledger['all_remaining_gaps_snapshot'] == gaps['gaps'], 'Unresolved gaps changed')
    check(ledger['parent_gap_status'] == study['parent_gap_status'] == 'partly_answered_not_closed', 'Unsupported gap closure')
    check(approval['retained_global_holds'] == ledger['retained_global_holds'] == study['retained_global_holds'], 'Hold drift')
    check(approval['boundaries'] == {'catalogue_changed':False,'canonical_changed':False,'database_writes':False,'holds_released':[],'holder_records_added':0,'exercise_search_restarted':False}, 'Authorization boundary drift')
    check(next_step['status'] == 'identified_not_started', 'Next work incorrectly claimed as started')
    check(next_step['scope']['comparisons'] == [['gpo-0348','gpo-0382'],['gpo-0349','gpo-0383']], 'Next scope drift')
    for file in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', file.read_text()):
            check(target == 'verification.json' or (file.parent / target).exists(), 'Broken local link: ' + target)
    return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':prior['warnings'],'accepted_ids':IDS,'protected_files_checked':len(pins),'exact_scopes_and_snapshots_preserved':not errors,'retained_spine_holds':ledger['retained_global_holds'],'retained_gap_ids':[g['id'] for g in gaps['gaps']],'next_step':'ACT-G1 representation readiness; identified, not started','catalogue_or_canonical_application':False,'exercise_search_restarted':False,'prior_study_validation':prior,'scope':'Acceptance scope, references and file integrity; not fresh legal review, independent review or live database audit.'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
