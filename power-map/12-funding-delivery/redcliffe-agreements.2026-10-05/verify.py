"""Read-only structural checks; not a source-truth test or canonical importer."""

from copy import deepcopy
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import unquote

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
PREDECESSOR = PACKAGE.parent / 'redcliffe-feasibility.2026-10-05'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(data, previous):
    sources = {s['id']: s for s in data['sources']}
    findings = {f['id']: f for f in data['findings']}
    prior_sources = {s['id']: s for s in previous['sources']}
    prior_gaps = {g['id'] for g in previous['gaps']}
    require(len(sources) == len(data['sources']), 'Duplicate sources')
    require(len(findings) == len(data['findings']), 'Duplicate findings')
    require(len({s['url'] for s in sources.values()}) == len(sources), 'Duplicate URL')
    require(data['scope_inherited'] is True, 'Scope changed')
    require(all(v is False for v in data['controls'].values()), 'Authority expanded')
    counts = data['counts']
    require(counts['selected_source_references'] == len(sources), 'Source count drift')
    require(counts['findings'] == len(findings), 'Finding count drift')
    require(all(counts[k] == 0 for k in ('source_bytes_persisted', 'canonical_records_created', 'staging_records_created', 'new_award_events')), 'Records or events promoted')
    reinspected = 0
    for s in sources.values():
        require(s['url'].startswith('https://'), 'Invalid source URL')
        date.fromisoformat(s['accessed_on'])
        if s['publication_date']:
            date.fromisoformat(s['publication_date'])
        require(s['storage_mode'] == 'reference_only', 'Storage changed')
        require(s['source_bytes_persisted'] == 0 and s['snapshot_sha256'] is None and s['archival_clearance'] is False, 'Archival assertion')
        require(s['inspection_extent'] and s['limits'], 'Missing inspection limits')
        if s['predecessor_source_id']:
            require(s['predecessor_source_id'] in prior_sources, 'Unknown previous source')
            require(s['url'] == prior_sources[s['predecessor_source_id']]['url'], 'Same-URL lineage mismatch')
            reinspected += 1
    require(counts['same_url_reinspections'] == reinspected, 'Reinspection count drift')
    require(counts['new_source_urls'] == len(sources) - reinspected, 'New URL count drift')
    for f in findings.values():
        require(f['source_ids'] and set(f['source_ids']) <= sources.keys(), 'Unknown finding source')
        require(all(sources[s]['disposition'] == 'used_for_findings' for s in f['source_ids']), 'Lead promoted')
        require(f['limit'] and f['locator'], 'Missing claim limit or locator')
        require(f['review_state'] == 'local_research_not_canonical' and f['causal_influence_established'] is False, 'Evidence promoted')
    require(findings['a02']['evidence_level'] == 'program_commitment', 'Program terms promoted')
    require(findings['a02']['actual_payments'] is None and findings['a02']['centre_government_split'] is None, 'Payments or split invented')
    require(findings['a03']['current_execution_date'] is None and findings['a03']['current_effective_date'] is None and findings['a03']['retroactive_application_established'] is False, 'Current version backdated')
    require(findings['a05']['contractual_start_date'] is None and findings['a05']['actual_first_service_date'] is None and findings['a05']['contractual_delay_established'] is False, 'Tender date promoted')
    require(findings['a06']['contractual_obligations_verified'] is False, 'Plan promoted to contract')
    require(findings['a07']['participant_denominator'] is None, 'Participation denominator invented')
    gaps = data['gap_updates']
    require(len(gaps) == counts['gap_updates'] == len(prior_gaps), 'Gap count drift')
    require({g['predecessor_gap_id'] for g in gaps} == prior_gaps, 'Gap lineage lost')
    require(all(g['status'] in ('open', 'open_access_limited', 'narrowed_not_closed') for g in gaps), 'Gap closed without evidence')
    questions = data['question_updates']
    require(len(questions) == 6 and {q['id'] for q in questions} == {f'q{i}' for i in range(1, 7)}, 'Question coverage drift')
    for q in questions:
        require(q['status'] == 'partial', 'Completeness overstated')
        require(set(q['finding_ids']) <= findings.keys() and set(q['gap_ids']) <= prior_gaps, 'Unknown question reference')
    require(all(v is False for v in data['review'].values()), 'Human approval invented')
    inspection = data['inspection']
    require(inspection['source_bytes_downloaded_into_memory'] is True, 'Retrieval history erased')
    require(inspection['source_bytes_persisted'] == 0 and inspection['full_text_copies_retained'] is False, 'Source retained')
    require(all(inspection[k] is False for k in ('visual_verification_completed', 'pdf_docx_equivalence_verified', 'all_documents_read_in_full', 'source_reuse_cleared')), 'Inspection overstated')


def main():
    data = json.loads((PACKAGE / 'evidence-ledger.json').read_text())
    previous = json.loads((PREDECESSOR / 'evidence-ledger.json').read_text())
    validate(data, previous)
    guards = [
        ('payment invention', lambda d: d['findings'][1].update(actual_payments=1500000)),
        ('version backdating', lambda d: d['findings'][2].update(current_effective_date='2024-01-01')),
        ('contractual delay inference', lambda d: d['findings'][4].update(contractual_delay_established=True)),
        ('plan as contract', lambda d: d['findings'][5].update(contractual_obligations_verified=True)),
        ('lead promoted', lambda d: d['findings'][0].update(source_ids=['r10'])),
        ('source archival clearance', lambda d: d['sources'][0].update(archival_clearance=True)),
        ('human approval', lambda d: d['review'].update(p_signoff=True)),
        ('portal authority', lambda d: d['controls'].update(account_creation_allowed=True)),
    ]
    for label, mutate in guards:
        changed = deepcopy(data)
        mutate(changed)
        try:
            validate(changed, previous)
        except ValueError:
            continue
        raise ValueError(f'Guard failed: {label}')
    protected = json.loads((PACKAGE / 'protected-files.json').read_text())['files']
    for relative, expected in protected.items():
        require(re.fullmatch(r'[a-f0-9]{64}', expected), f'Invalid hash: {relative}')
        require(sha256((ROOT / relative).read_bytes()).hexdigest() == expected, f'Predecessor changed: {relative}')
    links = 0
    for document in (PACKAGE / 'README.md', PACKAGE.parent / 'README.md'):
        for target in re.findall(r'\]\(([^)]+)\)', document.read_text()):
            if '://' not in target:
                require((document.parent / unquote(target.split('#')[0])).exists(), f'Broken link: {target}')
                links += 1
    print(json.dumps({'result': 'pass', **data['counts'], 'institutional_questions': 6, 'negative_guards': len(guards), 'protected_files': len(protected), 'local_links': links, 'network_or_write_operations': 0}, indent=2))


if __name__ == '__main__':
    main()
