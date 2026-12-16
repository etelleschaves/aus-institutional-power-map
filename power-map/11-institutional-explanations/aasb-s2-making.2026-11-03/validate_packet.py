"""Read-only integrity checks for a bounded standard-making research packet."""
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


def validate():
    errors, warnings = [], []

    def check(condition, message):
        if not condition:
            errors.append(message)

    def pin(row):
        p = ROOT / row['path']
        check(p.is_file() and sha(p) == row['sha256'], 'Hash drift: ' + row['path'])

    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({r['path'] for r in baseline}) == 872, 'Baseline inventory')
    for row in baseline:
        pin(row)
    source_doc = read(HERE / 'sources.json')
    sources = {s['id']: s for s in source_doc['sources']}
    check(len(sources) == 5 and not source_doc['blocked_source_routes_requested'], 'Source/access inventory')
    texts, temp_count, pdf_count = {}, 0, 0
    for source in sources.values():
        check(not source['governed_archive'] and source['retrieved_at'] is None, 'Capture provenance promotion')
        for row in source['temporary_inputs']:
            p = Path(row['path'])
            if not p.is_file():
                warnings.append('Temporary input absent; not rechecked: ' + str(p))
                continue
            check(sha(p) == row['sha256'] and p.stat().st_size == row['bytes'], 'Temporary input drift: ' + str(p))
            temp_count += 1
            if p.suffix == '.txt':
                texts[p.name] = p.read_text()
            if p.suffix == '.pdf':
                info = subprocess.run(['/opt/homebrew/bin/pdfinfo', str(p)], capture_output=True, text=True, check=True).stdout
                match = re.search(r'^Pages:\s+(\d+)', info, re.M)
                check(match is not None and int(match.group(1)) == source['pdf_pages'], 'PDF page count')
                extracted = subprocess.run(['/opt/homebrew/bin/pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout
                txt = p.with_suffix('.txt')
                if txt.is_file():
                    check(extracted == txt.read_text(), 'PDF text derivation drift: ' + p.name)
                pdf_count += 1
    anchor_doc = read(HERE / 'anchors.json')
    anchors = {a['id']: a for a in anchor_doc['anchors']}
    check(len(anchors) == 7, 'Anchor inventory')
    fragments = 0
    for row in anchors.values():
        check(row['source_id'] in sources and bool(row['locator']), 'Source/locator missing')
        if row.get('file') in texts:
            content = texts[row['file']]
            if 'pdf_page' in row:
                content = content.split('\f')[row['pdf_page'] - 1]
            check(' '.join(row['fragment'].split()) in ' '.join(content.split()), 'Missing text fragment: ' + row['id'])
            fragments += 1
    visual = anchor_doc['visual_review']
    check(visual['standard_pages'] == [7, 15, 30] and visual['explanatory_pages'] == [2, 4] and not visual['independent_review'], 'Visual-review scope')
    images = 0
    for row in visual['images']:
        p = Path(row['path'])
        if p.is_file():
            check(sha(p) == row['sha256'], 'Rendered input drift')
            images += 1
        else:
            warnings.append('Temporary reviewed image absent: ' + str(p))
    timeline = read(HERE / 'timeline.json')
    events = {e['kind']: e for e in timeline['events']}
    check(len(events) == 8, 'Timeline inventory')
    for event in events.values():
        check(set(event['anchor_ids']) <= set(anchors), 'Timeline source link')
    check(events['instrument_making_date_as_documented']['date'] == '2024-09-20', 'Making date')
    check(events['registration_and_register_effective_metadata']['date'] == '2024-11-25', 'Registration metadata')
    check(events['express_instrument_legal_commencement']['date'] == '2024-12-31', 'Commencement conflation')
    check(events['start_of_reporting_period_application_rule']['date'] == '2025-01-01', 'Application conflation')
    findings_doc = read(HERE / 'findings.json')
    findings = {f['id']: f for f in findings_doc['findings']}
    check(len(findings) == 4 and findings_doc['chain_status'] == 'enabling_amendment_to_issued_instrument_link_documented', 'Finding scope')
    check({a for f in findings.values() for a in f['anchor_ids']} == set(anchors), 'Anchor coverage')
    dec = read(HERE / 'decisions.json')
    for key in ('authority_ref', 'prior_packet_ref', 'report_ref', 'sources_ref', 'anchors_ref', 'timeline_ref', 'findings_ref'):
        pin(dec[key])
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Decision attribution')
    check({r['finding_id'] for r in dec['rows']} == set(findings), 'Decision coverage')
    for row in dec['rows']:
        check(row['scope'] == findings[row['finding_id']]['qualification'], 'Decision qualification drift')
    prior = read(ROOT / 'power-map/13-government-positions/fair-work-statutory-authority.2026-11-03/decisions.json')
    check(dec['retained_holds'] == prior['retained_holds'] and not dec['holds_released'], 'Hold drift')
    check(not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'] and not dec['canonical_ids_allocated'], 'Application/adoption scope')
    check(dec['uploads'] == dec['external_communications'] == dec['blocked_routes_requested'] == 0, 'External/access scope')
    policy = read(ROOT / 'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
    check(not policy['readiness']['policy_adopted'] and len(policy['release_gates']) == 7 and all(g['status'] == 'not_satisfied_by_this_draft' for g in policy['release_gates']), 'Policy gates')
    nxt = read(HERE / 'next-step.json')
    check(nxt['not_started'] and not nxt['application_authorized'], 'Next-step promotion')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        if not target.startswith('https://') and target != 'verification.json':
            check((HERE / target).is_file(), 'Broken report link: ' + target)
    receipt = HERE / 'verification.json'
    if receipt.exists():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in pins:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors, 'warnings': warnings,
            'protected_files_checked': len(baseline), 'source_records': len(sources),
            'temporary_input_hashes_checked': temp_count, 'pdf_page_counts_and_text_derivations_checked': pdf_count,
            'text_fragments_checked': fragments, 'reviewed_image_hashes_checked': images,
            'anchors': len(anchors), 'timeline_events': len(events), 'accepted_findings': len(findings),
            'standard_making_link_documented': True, 'full_legal_validity_or_implementation_verified': False,
            'policy_adopted': False, 'policy_release_gates_unsatisfied': 7, 'retained_holds': dec['retained_holds'],
            'canonical_catalogue_schema_production_code_queue_or_hold_changes': False,
            'limits': ['Assistant review only; no independent review or live database check',
                       'Five selected PDF pages visually inspected, not full documents',
                       'Temporary inputs are not governed archives; missing inputs produce explicit recheck warnings',
                       'No company-specific coverage/compliance, causal influence or exhaustive validity assessment']}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
