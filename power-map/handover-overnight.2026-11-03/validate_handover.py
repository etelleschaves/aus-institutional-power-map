"""Read-only verification of saved overnight handover and its scoped inventory."""
from pathlib import Path
import hashlib
import json
import re
import sys
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAP = ROOT / 'power-map'
HANDOVER = MAP / 'Project_handover_overnight.2026-11-03.md'


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pin(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': digest(path)}


def check():
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    baseline = read(HERE / 'preservation-baseline.json')['files']
    indexed = {row['path']: row['sha256'] for row in baseline}
    require(len(baseline) == len(indexed) == 974, 'Expected 974 unique preservation pins')
    def verify(ref, protected=True):
        path = ROOT / ref['path']
        require(path.is_file(), 'Missing: ' + ref['path'])
        if path.is_file():
            require(digest(path) == ref['sha256'], 'Hash drift: ' + ref['path'])
        if protected:
            require(indexed.get(ref['path']) == ref['sha256'], 'Reference outside protected inventory: ' + ref['path'])
    for row in baseline:
        verify(row)
    case_index = read(HERE / 'case-index.json')
    cases = case_index['packets']
    actual_dirs = sorted(str(p.relative_to(ROOT)) for section in ['13-government-positions', '11-institutional-explanations'] for p in (MAP / section).glob('*.2026-11-03') if p.is_dir())
    require(sorted(row['packet'] for row in cases) == actual_dirs and len(cases) == 26, 'Dated packet coverage differs')
    require(case_index['explicit_case_approval_groups'] == 2 and case_index['explicit_case_approved_recommendations'] == 6, 'Approval summary differs')
    explicit = {}
    delegated = set()
    refs = 0
    holds = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652', 'JI1', 'JI2', 'JI3', 'JI4']
    for row in cases:
        for ref in [row['report'], row['verification'], row['decision_record']] + row['source_or_evidence_registers']:
            verify(ref)
            refs += 1
        for path in (ROOT / row['packet']).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                require(str(path.relative_to(ROOT)) in indexed, 'Unpinned packet file: ' + str(path))
        decision = read(ROOT / row['decision_record']['path'])
        require(decision['approval_actor'] == row['decision_actor'], 'Actor mismatch: ' + row['packet'])
        if row['decision_actor'] == 'user':
            require(decision['approved_decision_ids'] == row['decision_ids'], 'Explicit decision ID mismatch')
            require(decision['retained_global_holds'] == holds, 'Explicit acceptance holds differ')
            explicit[row['decision_record']['path']] = decision['approved_decision_ids']
        else:
            require(row['decision_actor'] == 'assistant_acting_under_delegated_authority', 'Unexpected actor')
            require(decision.get('user_reviewed_individual_findings', decision.get('individual_user_review')) is False, 'Individual user review attribution missing/incorrect')
            require(decision.get('independent_review') is False, 'Independent review attribution missing/incorrect')
            verify(decision['authority_ref'])
            delegated.add(row['decision_record']['path'])
    require(len(explicit) == 2 and sorted(x for ids in explicit.values() for x in ids) == sorted(['ACT1','ACT2','ACT3','ACT-G2-P1','ACT-G2-P2','ACT-G2-P3']), 'Explicit approval grouping differs')
    register = read(HERE / 'validation-register.json')['receipts']
    require(sorted(x['packet'] for x in register) == actual_dirs, 'Receipt coverage differs')
    for row in register:
        verify(row['receipt'])
        saved = read(ROOT / row['receipt']['path'])
        summary = {k: v for k, v in saved.items() if isinstance(v, (str, int, float, bool)) or k in ['errors','warnings','result','limits']}
        require(summary == row['recorded_result'], 'Saved verification summary differs: ' + row['packet'])
    blockers = read(HERE / 'source-access-blockers.json')
    require(blockers['network_requests_this_handover'] == 0, 'Unexpected network count')
    require(len(blockers['blocked_targets']) == len({r['target'] for r in blockers['blocked_targets']}) == 10, 'Denied target inventory differs')
    for row in blockers['blocked_targets']:
        verify(row['record_ref'])
        require(row['pending_or_uncertain'] is False, 'Unresolved action outcome')
    policy = read(MAP / '13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
    require(policy['status'] == 'research_only_revised_draft_not_adopted', 'Policy status changed')
    require(len(policy['release_gates']) == 7 and all(x['status'] == 'not_satisfied_by_this_draft' for x in policy['release_gates']), 'Policy gate status differs')
    links = []
    for document in [HANDOVER, HERE / 'packet-index.md']:
        for match in re.finditer(r'\[[^\]]+\]\(([^)]+)\)', document.read_text()):
            target = match.group(1).strip('<>')
            require('://' not in target, 'Unexpected remote link in navigation')
            path = (document.parent / unquote(target.split('#')[0])).resolve()
            # The receipt is produced after the initial check; all other targets must exist now.
            if path != HERE / 'verification.json':
                require(path.is_file(), 'Broken local link: ' + target)
            links.append({'from': str(document.relative_to(ROOT)), 'to': str(path.relative_to(ROOT))})
    outputs = sorted([HANDOVER] + [p for p in HERE.iterdir() if p.is_file() and p.name != 'verification.json'])
    output_pins = [pin(p) for p in outputs]
    receipt_path = HERE / 'verification.json'
    if receipt_path.exists():
        old = read(receipt_path)
        require(old['output_files'] == output_pins, 'Handover output drift since receipt')
        require(old['local_links_checked'] == len(links), 'Link count changed')
    # Recheck the preservation set after all other checks.
    for row in baseline:
        verify(row)
    return {
        'recorded_on': '2026-11-03', 'ok': not errors, 'errors': errors,
        'protected_files_checked': len(baseline), 'case_packets_indexed': len(cases),
        'case_reference_pins_checked': refs, 'saved_verification_summaries_checked': len(register),
        'explicit_case_approval_groups': len(explicit), 'explicit_case_approved_recommendations': 6,
        'distinct_delegated_decision_records': len(delegated), 'denied_targets_recorded': 10,
        'local_links_checked': len(links), 'retained_global_holds': holds,
        'nsw_release_gates_unsatisfied': 7, 'remote_requests': 0,
        'historical_validators_rerun': 0, 'live_database_inspected': False,
        'scope_limits': [
            'Scoped file preservation and navigation audit; not a whole-workspace audit.',
            'Historical verification summaries reproduced exactly, not historical checks reexecuted.',
            'No new source access, source authenticity determination or independent human/legal review.',
            'No source archival, backup/restore test, canonical/catalogue application or policy adoption.',
            'Source denials are historical recorded outcomes, not new denied actions.'
        ],
        'output_files': output_pins
    }


if __name__ == '__main__':
    result = check()
    print(json.dumps(result, indent=2))
    sys.exit(0 if result['ok'] else 1)
