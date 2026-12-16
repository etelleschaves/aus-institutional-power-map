"""Read-only integrity and targeted comparison checks; not a causation test."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def normalized(text):
    return ' '.join(text.split()).replace('- ', '-')


def validate():
    errors, warnings = [], []

    def check(ok, message):
        if not ok:
            errors.append(message)

    def pin(row):
        p = ROOT / row['path']
        check(p.is_file() and sha(p) == row['sha256'], 'Hash drift: ' + row['path'])

    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({r['path'] for r in baseline}) == 882, 'Baseline inventory')
    for row in baseline:
        pin(row)
    srcdoc = read(HERE / 'sources.json')
    sources = {s['id']: s for s in srcdoc['sources']}
    check(len(sources) == 3 and srcdoc['blocked_requests'] == 0, 'Source/access scope')
    texts, inputs, pdfs = {}, 0, 0
    for source in sources.values():
        check(source['retrieved_at'] is None and not source['governed_archive'], 'Provenance promotion')
        for row in source['inputs']:
            p = Path(row['path'])
            if p.exists():
                check(sha(p) == row['sha256'] and p.stat().st_size == row['bytes'], 'Input drift: ' + str(p))
                inputs += 1
            else:
                warnings.append('Temporary input missing; not rechecked: ' + str(p))
        pdf, txt = Path(source['pdf_path']), Path(source['text_path'])
        if txt.exists():
            texts[source['id']] = txt.read_text().split('\f')
        if pdf.exists():
            info = subprocess.run(['/opt/homebrew/bin/pdfinfo', str(pdf)], capture_output=True, text=True, check=True).stdout
            m = re.search(r'^Pages:\s+(\d+)', info, re.M)
            check(m is not None and int(m.group(1)) == source['pages'], 'PDF page count')
            if txt.exists():
                extracted = subprocess.run(['/opt/homebrew/bin/pdftotext', '-layout', str(pdf), '-'], capture_output=True, text=True, check=True).stdout
                check(extracted == txt.read_text(), 'PDF text derivation')
            pdfs += 1
    checks = 0
    if 'IC-S1' in texts and 'IC-S2' in texts:
        ed, final = texts['IC-S1'], texts['IC-S2']
        p = lambda pages, n: normalized(pages[n - 1])
        checks_list = [
            ('October 2023' in p(ed, 1) and '1 March 2024' in p(ed, 1), 'ED version/deadline'),
            ('Aus28.1' in p(ed, 55) and 'may also disclose' in p(ed, 55), 'Draft optional route'),
            (all(x in p(ed, 57) for x in ('Aus32.1', 'may disclose', 'shall refer to', 'ANZSIC')), 'Draft conditional modality'),
            ('Aus28.1' not in ' '.join(final[6:45]) and 'Aus32.1' not in ' '.join(final[6:45]), 'Final operative omission'),
            ('Aus37.1' in p(ed, 58) and 'ANZSIC' in p(ed, 58), 'Draft target reference'),
            ('Aus37.1' in p(final, 15) and 'cross-industry metrics' in p(final, 15) and 'ANZSIC' not in p(final, 15), 'Final target reference'),
            (all(x in p(ed, 72) for x in ('AusB67.1', 'shall consider the cross-industry metrics', 'may also consider', 'ANZSIC', '[draft] ASRS 1')), 'Draft guidance'),
            (all(x in p(final, 29) for x in ('AusB67.1', 'shall consider the cross-industry metrics', 'Appendix D')) and 'ANZSIC' not in p(final, 29), 'Final guidance'),
            (re.search(r'\(b\)\s*\[Deleted by the AASB\]', p(ed, 55)) is not None and re.search(r'\(b\)\s*\[deleted by the AASB\]', p(final, 12)) is not None, '28(b) continuity'),
            (all(re.search(r'32\s+\[Deleted by the AASB\]', p(pages, n)) for pages, n in [(ed, 57), (final, 14)]), '32 continuity'),
            ('Deleted IFRS S2 text is not part' in p(final, 46), 'Deleted annex boundary'),
            ('accompanies, but is not part of' in p(final, 47), 'Basis boundary'),
            (all(x in p(ed, 91) + p(ed, 92) for x in ('BC39', 'BC40', 'BC41', 'BC42')), 'Draft explanation anchors'),
            (all(x in p(final, 50) + p(final, 51) for x in ('BC28', 'BC29', 'BC30', 'interim measure', '2030')), 'Final explanation anchors')]
        for ok, label in checks_list:
            check(ok, label)
            checks += 1
    comparisons = read(HERE / 'comparison.json')
    rows = {r['id']: r for r in comparisons['rows']}
    check(len(rows) == 4 and not comparisons['full_standard_diff'] and not comparisons['later_amendments_assessed'], 'Comparison scope')
    for row in rows.values():
        check(bool(row['qualification']), 'Unqualified comparison')
        for side in ('ed', 'final'):
            ref = row[side]
            check(ref['source_id'] in sources and all(1 <= n <= sources[ref['source_id']]['pages'] for n in ref['pages']), 'Comparison locator')
    process = read(HERE / 'process-evidence.json')
    accounts = {a['id']: a for a in process['accounts']}
    check(len(accounts) == 3 and not process['stakeholder_influence_inferred'] and process['submissions_independently_reviewed'] == 0 and not process['basis_is_operative_rule'], 'Process overclaim')
    visual = read(HERE / 'visual-review.json')
    check(visual['ed_pages'] == sources['IC-S1']['visual_pages'] and visual['final_pages'] == sources['IC-S2']['visual_pages'] and not visual['independent_review'], 'Visual scope')
    images = 0
    for row in visual['images']:
        pth = Path(row['path'])
        if pth.exists():
            check(sha(pth) == row['sha256'], 'Reviewed-image drift')
            images += 1
        else:
            warnings.append('Temporary reviewed image missing: ' + str(pth))
    findings = {f['id']: f for f in read(HERE / 'findings.json')['findings']}
    check(len(findings) == 3 and {x for f in findings.values() for x in f['comparison_ids']} == set(rows), 'Comparison coverage')
    check({x for f in findings.values() for x in f['process_ids']} == set(accounts), 'Process coverage')
    dec = read(HERE / 'decisions.json')
    for key in ('authority_ref', 'prior_packet_ref', 'report_ref', 'sources_ref', 'comparison_ref', 'process_ref', 'findings_ref', 'visual_ref'):
        pin(dec[key])
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Attribution')
    check({r['finding_id'] for r in dec['rows']} == set(findings), 'Decision coverage')
    for row in dec['rows']:
        check(row['scope'] == findings[row['finding_id']]['qualification'], 'Decision scope drift')
    prior = read(HERE.parent / 'aasb-s2-making.2026-11-03/decisions.json')
    check(dec['retained_holds'] == prior['retained_holds'] and not dec['holds_released'], 'Hold drift')
    check(not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'] and not dec['canonical_ids_allocated'], 'Application/adoption scope')
    check(dec['blocked_routes_requested'] == dec['uploads'] == dec['external_communications'] == 0, 'External scope')
    policy = read(ROOT / 'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
    check(not policy['readiness']['policy_adopted'] and len(policy['release_gates']) == 7 and all(g['status'] == 'not_satisfied_by_this_draft' for g in policy['release_gates']), 'Policy gate drift')
    nxt = read(HERE / 'next-step.json')
    check(nxt['not_started'] and not nxt['application_authorized'], 'Next-step scope')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        if not target.startswith('https://') and target != 'verification.json':
            check((HERE / target).is_file(), 'Broken report link')
    receipt = HERE / 'verification.json'
    if receipt.exists():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in pins:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors, 'warnings': warnings,
            'protected_files_checked': len(baseline), 'source_records': len(sources), 'temporary_input_hashes_checked': inputs,
            'pdf_page_counts_and_text_derivations_checked': pdfs, 'targeted_text_checks': checks,
            'reviewed_image_hashes_checked': images, 'comparison_rows': len(rows), 'process_accounts': len(accounts),
            'accepted_findings': len(findings), 'stakeholder_influence_established': False,
            'policy_adopted': False, 'policy_release_gates_unsatisfied': 7, 'retained_holds': dec['retained_holds'],
            'canonical_catalogue_schema_production_code_queue_or_hold_changes': False,
            'limits': ['Selected original-version comparison only; no independent substantive review',
                       'No causal stakeholder attribution, current-law or implementation conclusion',
                       'Temporary sources/images are not governed archives; absent inputs produce explicit warnings']}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
