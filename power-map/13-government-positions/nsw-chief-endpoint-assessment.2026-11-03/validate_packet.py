"""Read-only research-record validation. Worked examples are not runtime tests."""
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
    check(len(baseline) == len({r['path'] for r in baseline}) == 827, 'Baseline inventory')
    for row in baseline:
        pin(row)
    inputs = read(HERE / 'inputs.json')
    refs = inputs['refs']
    for row in refs.values():
        pin(row)
    copies = inputs['local_reading_copy_checks']
    study = read(ROOT / refs['study']['path'])
    by_id = {r['id']: r for r in study['sources']}
    check({r['source_id'] for r in copies} == {'LCF-S1', 'LCF-S2'}, 'Reading-copy scope')
    for row in copies:
        p = Path(row['path'])
        check(p.is_file() and sha(p) == row['sha256'] == row['expected_sha256'] == by_id[row['source_id']]['sha256'], 'Reading-copy hash mismatch')
        check(p.stat().st_size == row['bytes'], 'Reading-copy length mismatch')
        check(not row['governed_archive_created'] and not row['new_visual_review'] and row['remote_retrieved_at'] is None, 'Unsupported source claim')
    check(inputs['remote_requests'] == 0 and not inputs['independent_review'], 'Research scope drift')
    draft = read(ROOT / refs['draft']['path'])
    check(draft['status'] == 'research_only_proposed_not_adopted' and not draft['adopted'], 'Original draft status')
    assessment = read(HERE / 'assessment.json')
    pin(assessment['draft_ref'])
    findings = {r['id']: r for r in assessment['findings']}
    safeguards = {r['id'] for r in draft['safeguards']}
    check(len(findings) == 8 and assessment['recommendation'] == 'revise_before_considering_adoption' and not assessment['policy_adopted'], 'Assessment disposition')
    for row in findings.values():
        check(set(row['input_keys']) <= set(refs) and set(row['draft_safeguards']) <= safeguards, 'Assessment reference missing')
    cases = read(HERE / 'cases.json')
    check(cases['kind'] == 'analytical_worked_examples_not_executable_tests' and not cases['runtime_tests_executed'], 'Runtime test overclaim')
    check(len(cases['cases']) == len({r['id'] for r in cases['cases']}) == 10 and cases['canonical_ids_allocated'] == [], 'Case scope')
    for row in cases['cases']:
        check(set(row['finding_ids']) <= set(findings), 'Unknown finding in case')
    dec = read(HERE / 'decisions.json')
    for key in ['authority_ref', 'draft_ref', 'report_ref', 'assessment_ref', 'cases_ref', 'inputs_ref']:
        pin(dec[key])
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Review attribution')
    check(not any(dec[k] for k in ['policy_adopted', 'implementation_authorized', 'application_authorized']) and dec['canonical_ids_allocated'] == [], 'Unauthorized adoption/application/IDs')
    prior = read(ROOT / refs['prior_decisions']['path'])
    check(dec['retained_holds'] == prior['retained_holds'] and dec['holds_released'] == [], 'Hold drift')
    check(dec['uploads'] == dec['external_communications'] == 0, 'External action scope')
    nxt = read(HERE / 'next-step.json')
    check(nxt['source_ids'] == ['LCF-S1', 'LCF-S2'] and not nxt['fresh_user_decision_required_for_this_research'] and nxt['no_remote_requests_required'], 'Independent next task scope')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        check(target == 'verification.json' or (HERE / target).is_file(), 'Broken local link')
    receipt = HERE / 'verification.json'
    if receipt.exists():
        recorded = read(receipt)['packet_files']
        check({r['path'] for r in recorded} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in recorded:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'local_pdf_hashes_matched': len(copies),
            'assessment_findings': len(findings), 'worked_examples': len(cases['cases']),
            'runtime_tests_executed': False, 'remote_requests': 0,
            'recommendation': assessment['recommendation'], 'policy_adopted': False,
            'canonical_ids_allocated': 0, 'retained_holds': dec['retained_holds'],
            'canonical_catalogue_schema_code_queue_or_hold_changes': False,
            'fresh_user_decision_needed_for_next_research': False,
            'limits': ['Research-record consistency, not implementation validation or independent review',
                       'Existing PDF byte identity only; no fresh legal/visual review or archive',
                       'No live database, postcommit correction or backup/restore tests']}

if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
