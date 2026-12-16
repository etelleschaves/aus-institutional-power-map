"""Read-only successor integrity checks; not legal verification or acceptance."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[2]


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    errors = []
    spec = importlib.util.spec_from_file_location('original_validator', PACKET / 'validate_packet.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    prior = module.validate()
    errors.extend(prior['errors'])
    pins = read(HERE / 'preservation.json')['original_packet_files']
    for pin in pins:
        path = ROOT / pin['path']
        if not path.is_file() or digest(path) != pin['sha256']:
            errors.append('Original packet drift: ' + pin['path'])
    original = read(PACKET / 'findings.json')
    successor = read(HERE / 'reviewed-proposals.json')
    rows = successor['proposals']
    if len(rows) != 3:
        errors.append('Unexpected proposal count')
    if successor['human_approval'] or successor['independent_review'] or successor['canonical_changes'] or successor['catalogue_changes']:
        errors.append('Unsupported approval, review or change claim')
    if successor['retained_holds'] != original['retained_holds']:
        errors.append('Hold drift')
    for old, new in zip(original['findings'], rows):
        for key in old.keys() - {'assertion_type', 'legal_basis_summary', 'evidence'}:
            if old[key] != new[key]:
                errors.append('Substantive proposal drift: ' + old['id'] + '/' + key)
        if new['statutory_basis']['statement'] != old['legal_basis_summary'] or new['statutory_basis']['evidence'] != old['evidence']:
            errors.append('Statutory basis drift: ' + old['id'])
        if new['statutory_basis']['assertion_type'] != 'declared' or new['record_kind'] != 'analyst_research_recommendation' or new['canonical_assertion_type'] is not None:
            errors.append('Uncorrected metadata: ' + old['id'])
        if new['accepted'] or new['applied']:
            errors.append('Proposal accepted or applied: ' + old['id'])
    visual = read(HERE / 'visual-review.json')
    if len(visual['sources']) != 6 or sum(len(s['pdf_pages_one_based']) for s in visual['sources']) != 20:
        errors.append('Visual scope mismatch')
    source_ids = {s['id'] for s in read(PACKET / 'sources.json')['sources']}
    available = 0
    for item in visual['sources']:
        if item['source_id'] not in source_ids:
            errors.append('Unknown visual source')
        path = Path(item['temporary_download'])
        if path.exists():
            available += 1
            if digest(path) != item['sha256']:
                errors.append('Temporary reviewed PDF drift: ' + item['source_id'])
    for path in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            if not target.startswith('https://') and not (path.parent / target.split('#')[0]).exists():
                errors.append('Broken local link: ' + target)
    return {'ok':not errors, 'errors':errors, 'protected_prior_files':prior['protected_files'], 'original_packet_files_checked':len(pins), 'proposals':len(rows), 'exact_statements_and_scopes_preserved':not errors, 'visual_sources':6, 'visual_pages':20, 'temporary_PDF_hashes_checked':available, 'scope':'Integrity and boundary validation; not legal truth or research acceptance'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
