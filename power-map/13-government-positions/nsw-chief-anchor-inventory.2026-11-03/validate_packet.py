"""Read-only PDF-byte, page-anchor and protected-state checks."""
import hashlib
import json
import re
import subprocess
from datetime import datetime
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
    check(len(baseline) == len({r['path'] for r in baseline}) == 836, 'Baseline inventory')
    for row in baseline:
        pin(row)
    provenance = read(HERE / 'provenance.json')
    for row in provenance['input_refs'].values():
        pin(row)
    inherited = {r['id']: r for r in read(ROOT / provenance['input_refs']['study']['path'])['sources']}
    texts = {}
    total_bytes = 0
    pages = 0
    check([s['source_id'] for s in provenance['sources']] == ['LCF-S1', 'LCF-S2'], 'Source scope')
    for source in provenance['sources']:
        p = Path(source['local_path'])
        check(p.is_file() and sha(p) == source['sha256'] == source['expected_sha256'] == inherited[source['source_id']]['sha256'], 'PDF byte identity')
        check(p.stat().st_size == source['byte_length'], 'PDF byte length')
        check(source['inherited_url'] == inherited[source['source_id']]['url'], 'Inherited URL mismatch')
        info = subprocess.check_output(['/opt/homebrew/bin/pdfinfo', '-rawdates', str(p)], text=True)
        fields = {k.strip(): v.strip() for line in info.splitlines() if ':' in line for k, v in [line.split(':', 1)]}
        check(int(fields['Pages']) == source['pdf_pages'], 'Page count mismatch')
        check(source['metadata_raw'] == {k: fields.get(k) for k in source['metadata_raw']}, 'Raw PDF metadata changed')
        expected = list(range(1, 9)) if source['source_id'] == 'LCF-S1' else [1]
        check([r['pdf_page'] for r in source['page_checks']] == source['new_visual_review']['pages'] == expected, 'Page scope mismatch')
        check(not source['new_visual_review']['independent'] and source['new_visual_review']['actor'] == 'assistant', 'Review attribution')
        check(source['original_remote_retrieved_at'] is None and not source['new_remote_response_received'] and not source['raw_pdf_archived_in_project'], 'Unsupported acquisition/archive claim')
        check(datetime.fromisoformat(source['local_check_completed_at'].replace('Z', '+00:00')).tzinfo is not None, 'Local check timestamp')
        for page in source['page_checks']:
            n = page['pdf_page']
            raw = subprocess.check_output(['/opt/homebrew/bin/pdftotext', '-layout', '-f', str(n), '-l', str(n), str(p), '-'])
            text = ' '.join(raw.decode().split())
            check(hashlib.sha256(text.encode()).hexdigest() == page['normalized_text_sha256'], 'Page text drift')
            texts[(source['source_id'], n)] = text
        total_bytes += source['byte_length']
        pages += len(expected)
    check(provenance['remote_requests'] == 0 and not provenance['temporary_artifacts_are_archive'], 'Remote/archive scope')
    anchors = read(HERE / 'anchors.json')
    pin(anchors['source_provenance_ref'])
    ids = {a['id'] for a in anchors['anchors']}
    check(len(ids) == len(anchors['anchors']) == anchors['anchor_count'] == 13, 'Anchor inventory')
    fragment_count = 0
    for anchor in anchors['anchors']:
        check(anchor['research_only'] and anchor['limits'], 'Anchor scope missing')
        for fragment in anchor['text_fragments']:
            key = (anchor['source_id'], fragment['pdf_page'])
            check(fragment['pdf_page'] in anchor['pdf_pages'] and key in texts and fragment['text'] in texts[key], 'Anchor not found: ' + anchor['id'])
            fragment_count += 1
    check(all(t['anchor'] in ids for t in anchors['temporal_evidence']) and not anchors['operational_validity_populated'], 'Temporal evidence boundary')
    check([t['date'] for t in anchors['temporal_evidence']] == ['2025-10-28', '2026-03-11', '2026-03-13', '2026-03-28'], 'Temporal distinctions')
    dec = read(HERE / 'decisions.json')
    for key in ['authority_ref', 'report_ref', 'provenance_ref', 'anchors_ref']:
        pin(dec[key])
    check(dec['approval_actor'] == 'assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'], 'Decision attribution')
    check(not dec['policy_adopted'] and not dec['application_authorized'] and dec['canonical_ids_allocated'] == [], 'Application boundary')
    prior = read(HERE.parent / 'nsw-chief-endpoint-assessment.2026-11-03/decisions.json')
    check(dec['retained_holds'] == prior['retained_holds'] and dec['holds_released'] == [], 'Hold drift')
    check(dec['uploads'] == dec['external_communications'] == 0, 'External action boundary')
    nxt = read(HERE / 'next-step.json')
    pin(nxt['assessment_ref'])
    pin(nxt['anchors_ref'])
    check(nxt['status'] == 'identified_not_started' and not nxt['fresh_research_approval_required'], 'Next-task scope')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        check(target == 'verification.json' or (HERE / target).is_file(), 'Broken report link')
    receipt = HERE / 'verification.json'
    if receipt.exists():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in pins:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors,
            'protected_files_checked': len(baseline), 'pdf_hashes_matched': 2,
            'local_source_bytes_checked': total_bytes, 'pages_text_checked': pages,
            'pages_visually_reviewed_by_assistant': pages, 'anchor_units': len(ids),
            'text_fragments_verified': fragment_count, 'remote_requests': 0,
            'policy_adopted': False, 'canonical_ids_allocated': 0,
            'retained_holds': dec['retained_holds'],
            'canonical_catalogue_schema_code_queue_or_hold_changes': False,
            'limits': ['Mechanical page checks do not independently certify meaning or visual review',
                       'Selected nine pages only; remaining 49 Act pages not reviewed',
                       'Original remote retrieval and acquisition chain remain unknown; no source archival',
                       'No missing historical HTML reconstructed; no live database or policy implementation checks']}

if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
