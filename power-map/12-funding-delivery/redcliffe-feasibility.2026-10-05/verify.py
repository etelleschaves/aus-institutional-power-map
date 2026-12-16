"""Read-only checks for this bounded research package, not a canonical importer."""

from copy import deepcopy
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import unquote


PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(scope, ledger):
    sources = {row['id']: row for row in ledger['sources']}
    findings = {row['id']: row for row in ledger['findings']}
    gaps = {row['id']: row for row in ledger['gaps']}
    actors = {row['id'] for row in scope['actor_candidates']}
    families = {row['id'] for row in scope['required_evidence_families']}
    require(len(sources) == len(ledger['sources']), 'Duplicate source IDs')
    require(len(findings) == len(ledger['findings']), 'Duplicate finding IDs')
    require(len(gaps) == len(ledger['gaps']), 'Duplicate gap IDs')
    require(len(actors) == len(scope['actor_candidates']), 'Duplicate actor IDs')
    require(len({s['url'] for s in sources.values()}) == len(sources), 'Duplicate URLs')
    require(scope['coverage']['source_reference_count'] == len(sources), 'Source count drift')
    require(scope['coverage']['case_count'] == 1, 'Case scope expanded')
    require(scope['selection']['active_new_cases'] == 1, 'New case silently activated')
    require(all(v is False for v in scope['controls'].values()), 'Authorization expanded')
    require(ledger['source_bytes_archived'] == ledger['canonical_records_created'] == ledger['staging_records_created'] == 0, 'Records or source bytes added')
    require(ledger['contacts_made'] is False, 'Contact made')
    for source in sources.values():
        require(source['url'].startswith('https://'), 'Non-HTTPS source')
        require(source['storage_mode'] == 'reference_only', 'Source storage changed')
        require(source['retained_source_bytes'] is False and source['snapshot_sha256'] is None, 'Source retention asserted')
        require(source['archival_clearance'] is False, 'Source clearance changed')
        require(source['inspection_extent'] and source['limits'], 'Missing source limits or locator')
        require(source['disposition'] in scope['coverage']['document_dispositions'], 'Invalid disposition')
        if source['access_state'] == 'search_discovery_only':
            require(source['accessed_on'] is None, 'Unopened lead marked accessed')
            date.fromisoformat(source['discovered_on'])
        else:
            date.fromisoformat(source['accessed_on'])
        if source['publication_date']:
            date.fromisoformat(source['publication_date'])
    for actor in scope['actor_candidates']:
        require(set(actor['source_ids']) <= sources.keys(), 'Unknown actor source')
        require(not actor.get('canonical_id'), 'Canonical identity asserted')
    for finding in findings.values():
        require(finding['source_ids'] and set(finding['source_ids']) <= sources.keys(), 'Unknown finding source')
        require(set(finding['actor_ids']) <= actors, 'Unknown finding actor')
        require(all(sources[s]['disposition'] != 'lead_only' for s in finding['source_ids']), 'Lead promoted to finding')
        require(finding['review_state'] == 'local_research_not_canonical', 'Review state promoted')
        require(finding['causal_influence_established'] is False, 'Causation asserted')
        require(finding['limit'], 'Missing finding limit')
        if finding['date']:
            date.fromisoformat(finding['date'])
    require(findings['f01']['date'] == '2024-11-22' and findings['f01']['date_role'] == 'tender_closing_date', 'Closing date conflated')
    require(findings['f02']['date'] is None, 'Award date invented')
    require(findings['f06']['date_role'] == 'official_opening_and_publication_date', 'Opening conflated with first service')
    require(findings['f09']['date'] == scope['research_cutoff'] and findings['f09']['date_role'] == 'retrieval_date_only', 'Current page backdated')
    amount = findings['f07']['amount']
    require(amount['value'] == 1500000 and amount['currency'] == 'AUD', 'Announced amount changed')
    require(amount['type'] == 'reported_joint_funding_amount', 'Amount type promoted')
    require(all(amount[k] is None for k in ('period', 'government_split', 'centre_contract_value', 'actual_payments')), 'Funding announcement turned into contract or payments')
    require(all(g['family'] in families for g in gaps.values()), 'Unknown evidence family')
    questions = ledger['six_questions']
    require(len(questions) == 6 and {q['id'] for q in questions} == {f'q{i}' for i in range(1, 7)}, 'Six questions incomplete')
    for question in questions:
        require(question['status'] == 'partial', 'Question completeness overstated')
        require(set(question['finding_ids']) <= findings.keys(), 'Unknown question finding')
        require(set(question['gap_ids']) <= gaps.keys(), 'Unknown question gap')
    return {'sources': len(sources), 'findings': len(findings), 'gaps': len(gaps), 'questions': len(questions)}


def main():
    scope = json.loads((PACKAGE / 'scope.json').read_text())
    ledger = json.loads((PACKAGE / 'evidence-ledger.json').read_text())
    summary = validate(scope, ledger)
    guards = [
        ('closing date conflation', lambda s, l: l['findings'][0].update(date_role='award_date')),
        ('invented award date', lambda s, l: l['findings'][1].update(date='2024-11-22')),
        ('announcement as payment', lambda s, l: l['findings'][6]['amount'].update(actual_payments=1500000)),
        ('backdated current page', lambda s, l: l['findings'][8].update(date='2025-10-13')),
        ('source retention', lambda s, l: l['sources'][0].update(retained_source_bytes=True)),
        ('lead promotion', lambda s, l: l['findings'][0].update(source_ids=['s12'])),
        ('silent source count change', lambda s, l: s['coverage'].update(source_reference_count=100)),
        ('unknown actor', lambda s, l: l['findings'][0].update(actor_ids=['unknown'])),
        ('canonical authorization', lambda s, l: s['controls'].update(canonical_import_allowed=True)),
        ('unopened lead marked accessed', lambda s, l: next(r for r in l['sources'] if r['id'] == 's16').update(accessed_on='2026-10-05')),
    ]
    for label, mutate in guards:
        changed_scope, changed_ledger = deepcopy(scope), deepcopy(ledger)
        mutate(changed_scope, changed_ledger)
        try:
            validate(changed_scope, changed_ledger)
        except ValueError:
            continue
        raise ValueError(f'Negative guard failed: {label}')
    protected = json.loads((PACKAGE / 'protected-files.json').read_text())['files']
    for relative, expected in protected.items():
        require(re.fullmatch(r'[a-f0-9]{64}', expected), f'Invalid predecessor hash: {relative}')
        require(sha256((ROOT / relative).read_bytes()).hexdigest() == expected, f'Predecessor changed: {relative}')
    link_count = 0
    for document in (PACKAGE / 'README.md', PACKAGE.parent / 'README.md'):
        for target in re.findall(r'\]\(([^)]+)\)', document.read_text()):
            if '://' not in target:
                require((document.parent / unquote(target.split('#')[0])).exists(), f'Broken local link: {target}')
                link_count += 1
    print(json.dumps({'result': 'pass', **summary, 'negative_guards': len(guards), 'protected_files': len(protected), 'local_links': link_count, 'network_or_write_operations': 0}, indent=2))


if __name__ == '__main__':
    main()
