"""Read-only integrity and scope checks, not legal verification or acceptance."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent
OLD = BASE / 'act-court-registry.2026-11-03'
ACCEPT = BASE / 'act-court-registry-acceptance.2026-11-03'


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    errors, warnings = [], []
    def check(ok, message):
        if not ok:
            errors.append(message)
    def check_pin(pin):
        path = ROOT / pin['path']
        check(path.is_file() and digest(path) == pin['sha256'], 'Pin drift: ' + pin['path'])
    pins = read(HERE / 'preservation-baseline.json')['files']
    check(len({p['path'] for p in pins}) == len(pins), 'Duplicate protected paths')
    for pin in pins:
        check_pin(pin)
    spec = importlib.util.spec_from_file_location('act_prior_review', OLD / 'review-followup/validate_review.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    prior = module.validate()
    errors.extend(prior['errors'])
    approval = read(ACCEPT / 'approval.json')
    ledger = read(ACCEPT / 'acceptance-ledger.json')
    successor = read(OLD / 'review-followup/reviewed-proposals.json')
    for key in ['approved_review_successor', 'approved_decision_sheet', 'review_assessment']:
        check_pin(approval[key])
    check(approval['approval_actor'] == 'user' and approval['user_instruction'] == 'Yes approved', 'Approval evidence drift')
    check(approval['approved_decision_ids'] == ['ACT1', 'ACT2', 'ACT3'], 'Approval IDs drift')
    check([r['decision_id'] for r in ledger['rows']] == approval['approved_decision_ids'], 'Ledger IDs drift')
    for row, proposal in zip(ledger['rows'], successor['proposals']):
        check_pin(row['study_ref'])
        check(row['accepted_scope'] == proposal['statement'] and row['accepted_proposal_snapshot'] == proposal, 'Accepted scope/snapshot drift: ' + row['decision_id'])
        check(row['status'] == 'accepted_bounded_research' and row['user_decision'] == 'accepted', 'Acceptance status drift')
    f = read(HERE / 'findings.json')
    sources = read(HERE / 'sources.json')
    source_ids = {s['id'] for s in sources['sources']}
    basis_ids = {b['id'] for b in f['statutory_basis']}
    gap_ids = {g['id'] for g in read(HERE / 'gaps.json')['gaps']}
    check_pin(f['accepted_predecessor'])
    check(f['retained_global_holds'] == approval['retained_global_holds'] == ledger['retained_global_holds'], 'Hold drift')
    check(not f['canonical_changes'] and not f['catalogue_changes'] and not f['holds_released'] and not f['new_exercise_evidence'], 'Boundary breach')
    check(f['status'] == 'pending_user_research_acceptance' and f['parent_gap_status'] == 'partly_answered_not_closed', 'Unsupported acceptance or closure')
    check([p['id'] for p in f['proposals']] == ['ACT-G2-P1', 'ACT-G2-P2', 'ACT-G2-P3'], 'Proposal IDs drift')
    for b in f['statutory_basis']:
        check(b['assertion_type'] == 'declared' and b['review_status'] == 'proposed', 'Basis metadata error')
        check(bool(b['evidence']), 'Missing statutory basis evidence')
        for e in b['evidence']:
            check(e['source_id'] in source_ids and bool(e['locator']), 'Broken evidence reference')
    for p in f['proposals']:
        check(p['record_kind'] == 'analyst_research_recommendation' and p['canonical_assertion_type'] is None, 'Inference conflated with canonical assertion')
        check(not p['accepted'] and not p['applied'] and p['review_status'] == 'proposed', 'Unsupported new acceptance/application')
        check(set(p['basis_ids']) <= basis_ids and bool(p['basis_ids']), 'Broken basis reference')
        check(set(p['gap_ids']) <= gap_ids and bool(p['alternatives']), 'Missing gap/alternative')
    for row in read(HERE / 'actors-and-conditions.json')['event_assessment_fields']:
        check(set(row['basis_ids']) <= basis_ids, 'Broken condition reference')
    check({'ACT-G1', 'ACT-G3', 'ACT-G4', 'G2-A', 'G2-B', 'G2-C'} <= gap_ids, 'Missing retained gap')
    review = read(HERE / 'review.json')
    check(not review['independent_review'] and not review['user_acceptance'], 'Unsupported reviewer claim')
    log = read(HERE / 'research-log.json')
    check(not log['exercise_search_restarted'] and not log['new_public_record_lead'], 'Exercise stopping condition violated')
    temp_count = 0
    for s in sources['sources']:
        path = Path(s['temporary_download'])
        if path.is_file():
            temp_count += 1
            check(digest(path) == s['sha256'] and path.stat().st_size == s['bytes'], 'Temporary source byte drift: ' + s['id'])
        else:
            warnings.append('Temporary source unavailable; no durable archive: ' + s['id'])
        check(s['archive_status'] == 'reference_only' and s['local_snapshot'] is None, 'Unsupported archival claim')
    law = next(s for s in sources['sources'] if s['id'] == 'ACT-G2-S1')
    check(law['pdf_pages_one_based'] == [1,20,21,25,26,31,32,140,154,155,174,177,178,179,180,181,182,183,184,185,187,188], 'Visual review scope drift')
    for path in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            if not target.startswith('https://'):
                # The receipt is created after this read-only validation returns.
                check(target == 'verification.json' or (path.parent / target.split('#')[0]).exists(), 'Broken local link: ' + target)
    return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(pins),'prior_review':prior,'accepted_ids':['ACT1','ACT2','ACT3'],'accepted_scopes_and_snapshots_preserved':not errors,'new_proposals':len(f['proposals']),'new_statutory_observations':len(f['statutory_basis']),'new_visual_pages':len(law['pdf_pages_one_based']),'source_PDF_hashes_checked':temp_count,'retained_holds':f['retained_global_holds'],'catalogue_or_canonical_application':False,'exercise_search_restarted':False,'scope':'Integrity, evidence references and authorization boundaries; not legal truth, database-state proof, independent review or research acceptance.'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
