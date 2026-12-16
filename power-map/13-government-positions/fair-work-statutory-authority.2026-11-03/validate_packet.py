"""Read-only integrity and text-anchor checks; not an exercise or legal-validity test."""
import hashlib
import json
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class TextReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out = []

    def handle_starttag(self, tag, attrs):
        if tag in ('p', 'tr', 'h1', 'h2', 'h3'):
            self.out.append('\n')

    def handle_data(self, data):
        self.out.append(data)


def validate():
    errors, warnings = [], []

    def check(ok, message):
        if not ok:
            errors.append(message)

    def pin(row):
        p = ROOT / row['path']
        check(p.is_file() and sha(p) == row['sha256'], 'Hash drift: ' + row['path'])

    baseline = read(HERE / 'preservation-baseline.json')['files']
    check(len(baseline) == len({r['path'] for r in baseline}) == 862, 'Baseline inventory')
    for row in baseline:
        pin(row)
    sources_doc = read(HERE / 'sources.json')
    sources = {s['id']: s for s in sources_doc['sources']}
    check(len(sources) == 5 and sources_doc['blocked_commission_requests_this_task'] == 0, 'Source/access scope')
    texts, checked_files, checked_derived = {}, 0, 0
    for sid, source in sources.items():
        check(source['url'].startswith('https://www.legislation.gov.au/'), 'Unexpected source host')
        check(source['retrieved_at'] is None and not source['governed_archive'] and not source['pdf_visual_review'], 'Provenance promotion')
        for row in source['temporary_files']:
            p = Path(row['path'])
            if not p.is_file():
                warnings.append('Temporary reading input unavailable; not rechecked: ' + str(p))
                continue
            check(sha(p) == row['sha256'] and p.stat().st_size == row['bytes'], 'Temporary input drift: ' + str(p))
            checked_files += 1
            if row['kind'] == 'derived_normalized_text':
                texts[sid] = p.read_text()
                html = p.with_suffix('.html')
                if html.is_file():
                    parser = TextReader()
                    parser.feed(html.read_text())
                    normalized = '\n'.join(' '.join(s.split()) for s in ''.join(parser.out).splitlines() if s.strip())
                    check(normalized == texts[sid], 'Text derivation mismatch: ' + sid)
                    check('Compilation No. 67' in normalized and 'Compilation date: 26 February 2025' in normalized, 'Wrong compilation: ' + sid)
                    checked_derived += 1
    temporal = read(HERE / 'temporal-scope.json')
    check(temporal['compilation_id'] == 'C2025C00150' and temporal['compilation_number'] == 67, 'Compilation identity')
    start, end = map(date.fromisoformat, temporal['register_interval_inclusive'])
    for row in temporal['case_dates']:
        check(start <= date.fromisoformat(row['date']) <= end and row['inside_interval'], 'Date outside selected interval')
    rules_doc = read(HERE / 'provisions.json')
    rules = {r['id']: r for r in rules_doc['rules']}
    check(len(rules) == 14 and rules_doc['no_exercise_inferred'], 'Rule inventory/scope')
    checked_anchors = 0
    for row in rules.values():
        check(row['source_id'] in sources and bool(row['limit']) and bool(row['provisions']), 'Unqualified or unlinked rule')
        check(row['evidence_class'] == 'statutory_rule_not_observed_exercise', 'Exercise promotion')
        if row['source_id'] in texts:
            check(row['text_check_fragment'] in texts[row['source_id']], 'Missing anchor: ' + row['id'])
            checked_anchors += 1
    findings = {f['id']: f for f in read(HERE / 'findings.json')['findings']}
    check(len(findings) == 5, 'Finding inventory')
    check({rid for f in findings.values() for rid in f['rule_ids']} == set(rules), 'Rule coverage')
    decisions = read(HERE / 'decisions.json')
    for key in ('authority_ref', 'input_packet_ref', 'report_ref', 'sources_ref', 'temporal_ref', 'provisions_ref', 'findings_ref'):
        pin(decisions[key])
    check(decisions['approval_actor'] == 'assistant_acting_under_delegated_authority' and not decisions['individual_user_review'] and not decisions['independent_review'], 'Attribution')
    check({r['finding_id'] for r in decisions['rows']} == set(findings), 'Decision coverage')
    for row in decisions['rows']:
        check(row['scope'] == findings[row['finding_id']]['scope'], 'Decision scope drift')
    previous = read(HERE.parent / 'fwc-wage-order-feasibility.2026-11-03/decisions.json')
    check(decisions['retained_holds'] == previous['retained_holds'] and not decisions['holds_released'], 'Hold drift')
    check(not decisions['policy_adopted'] and not decisions['catalogue_or_canonical_application'] and not decisions['canonical_ids_allocated'], 'Adoption/application scope')
    check(decisions['uploads'] == decisions['external_communications'] == decisions['blocked_commission_requests'] == 0, 'External/access scope')
    policy = read(HERE.parent / 'nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
    check(not policy['readiness']['policy_adopted'] and len(policy['release_gates']) == 7 and all(g['status'] == 'not_satisfied_by_this_draft' for g in policy['release_gates']), 'Policy gate drift')
    nxt = read(HERE / 'next-step.json')
    check(nxt['status'] == 'bounded_statutory_limb_complete_exercise_unresolved' and not nxt['attempted_in_this_task'], 'Next-step scope')
    for target in re.findall(r'\]\(([^)]+)\)', (HERE / 'README.md').read_text()):
        if not target.startswith('https://') and target != 'verification.json':
            check((HERE / target).is_file(), 'Broken report link: ' + target)
    receipt = HERE / 'verification.json'
    if receipt.is_file():
        pins = read(receipt)['packet_files']
        check({r['path'] for r in pins} == {str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p != receipt}, 'Packet inventory drift')
        for row in pins:
            pin(row)
    return {'ok': not errors, 'recorded_on': '2026-11-03', 'errors': errors, 'warnings': warnings,
            'protected_files_checked': len(baseline), 'source_records': len(sources),
            'temporary_input_hashes_checked': checked_files, 'text_derivations_checked': checked_derived,
            'text_fragments_checked': checked_anchors, 'provision_entries': len(rules), 'accepted_findings': len(findings),
            'compilation_id': temporal['compilation_id'], 'statutory_limb_complete_with_stated_limits': True,
            'actual_exercise_verified': False, 'governed_source_archives_created': 0,
            'policy_adopted': False, 'policy_release_gates_unsatisfied': 7,
            'retained_holds': decisions['retained_holds'],
            'canonical_catalogue_schema_production_code_queue_or_hold_changes': False,
            'limits': ['No independent substantive review or live database verification',
                       'Temporary files may disappear; missing inputs produce explicit recheck warnings',
                       'No decision/order inspection, actual panel evidence or exhaustive external-modifications audit']}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
