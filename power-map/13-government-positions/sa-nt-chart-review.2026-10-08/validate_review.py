"""Read-only evidence-review gate; deliberately has no catalogue-application API.

Release checks bind the actual research inputs and immutable earlier receipts.
Semantic tests can disable those seals to test the independent scope and evidence
rules. Neither mode establishes identity, present staffing or legal authority.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = HERE.parent
PARENT = AREA / 'population-batch-19.2026-10-08'
DATE = '2026-10-08'
CATALOGUE_SHA = '48bf284546143f4479a527ad8ffbb0c7294085750be9ca32d97db3d9ad6ec07d'
INPUT_FILES = ('scope.json', 'preservation-baseline.json', 'historical-comparison.json',
               'research-sa.json', 'research-nt.json', 'recommendations.json')
# Filled after the evidence and recommendations have been reviewed, never by the
# validator itself. A missing or incomplete seal set fails release validation.
INPUT_HASHES = {
    'scope.json': '8c3ad721b12c58c508984e8e98de8f9d2eded783a0b664e6dcdf6f42b22bdf00',
    'preservation-baseline.json': 'e21cb00d9326ccb63c8fe1b31cd5717ca42c47d0bb029adb9e1caaae2db21fbd',
    'historical-comparison.json': 'c00d34f264dda0589abed32d18e164ceedb95a0fa88b9f3ac197382706dcc792',
    'research-sa.json': '108094ddd186103489226c8742f088df560df92a7c7b7fa791d9b777a8022209',
    'research-nt.json': 'b2ae644d3c2a5037469988236788997f3024078c04830a265b9ce782c980968a',
    'recommendations.json': '25ef2bc43dba218d9dacbf691526d111d6580f8c34f998c661e380517e1409b9',
}
INSTITUTIONS = [
    {'key': 'sa_premier_cabinet', 'body_id': 'gpb-0122', 'jurisdiction': 'SA',
     'label': 'Department of the Premier and Cabinet'},
    {'key': 'sa_treasury_finance', 'body_id': 'gpb-0123', 'jurisdiction': 'SA',
     'label': 'Department of Treasury and Finance'},
    {'key': 'nt_cmc', 'body_id': 'gpb-0127', 'jurisdiction': 'NT',
     'label': 'Department of the Chief Minister and Cabinet'},
    {'key': 'nt_dtf', 'body_id': 'gpb-0128', 'jurisdiction': 'NT',
     'label': 'Department of Treasury and Finance'},
]
COMPARISONS = ['gpo-0243', 'gpo-0244', 'gpo-0245', 'gpo-0247', 'gpo-0248', 'gpo-0249']
HEADS = ['gpo-0242', 'gpo-0246', 'gpo-0258', 'gpo-0259']
BOUNDARIES = {'catalogue_changed': False, 'catalogue_descriptions': 642,
              'new_position_ids_allocated': False, 'holders_retained': False,
              'identity_cases_decided': 0, 'aliases_approved': False,
              'authority_edges_added': False, 'canonical_changed': False,
              'database_writes': False, 'outreach': 'prohibited', 'mcp_deployment': False}
ACTOR = {'kind': 'assistant', 'role': 'P', 'human_review_claimed': False}
SA_SOURCES = [
    ('sa-dpc-landing-20261008', 'https://www.dpc.sa.gov.au/about-the-department/strategic-direction',
     'html_read', 'page_footer', '2026-09-22'),
    ('sa-dpc-chart-20261008', 'https://www.dpc.sa.gov.au/about-the-department/strategic-direction/DPC-organisational-chart.pdf',
     'pdf_text_read', 'printed_chart_date_text_only', '2026-09-10'),
    ('sa-dtf-landing-20261008', 'https://www.treasury.sa.gov.au/about/our-branches',
     'html_read', 'page_footer', '2026-10-06'),
    ('sa-dtf-chart-20261008', 'https://www.treasury.sa.gov.au/__data/assets/pdf_file/0005/1157549/DTF-Organisational-Structure-external-14.09.26.pdf',
     'pdf_text_read', 'printed_chart_updated_date_text_only', '2026-09-14'),
]
NT_SOURCES = [
    ('sant-nt-s01', 'https://cmc.nt.gov.au/about-us', 'html_read', None, None),
    ('sant-nt-s02', 'https://cmc.nt.gov.au/media/docs/about-us/cmc-org-structure.pdf',
     'pdf_text_read_visual_unverified', 'chart_as_at', None),
    ('sant-nt-s03', 'https://treasury.nt.gov.au/about-us', 'html_read',
     'referenced_arrangements_date', '2019-07-01'),
    ('sant-nt-s04', 'https://treasury.nt.gov.au/pms/corporate/1-January-2022-Org-Chart.pdf',
     'pdf_text_read_visual_unverified', 'chart_as_at_text_only', '2022-01-01'),
    ('sant-nt-s05', 'https://treasury.nt.gov.au/publications/annual-reports', 'html_read',
     'linked_report_period', '2024-25'),
    ('sant-nt-s06', 'https://treasury.nt.gov.au/__data/assets/pdf_file/0004/1566274/2024-25-dtff-annual-report.pdf',
     'unavailable', 'report_period_from_landing_page', '2024-25'),
    ('sant-nt-s07', 'https://treasury.nt.gov.au/dtf/nttc/about-nttc', 'html_read', None, None),
]


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(left, right):
    """JSON equality preserves the distinction between false and zero."""
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def safe(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('out-of-repository dependency')
    return path


def supplied(value, name):
    return read(HERE / name) if value is None else value


def require(errors, condition, label):
    if not condition:
        errors.append(label)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def forbidden_assertions(value, prefix='research'):
    """Reject conflicting structured application claims even as extra fields."""
    errors = []
    null_fields = {'new_position_id', 'proposed_position_id', 'holder', 'valid_from',
                   'valid_to', 'canonical_entity_id', 'identity_outcome', 'capacity'}
    if isinstance(value, dict):
        for field, child in value.items():
            label = prefix + '/' + field
            if field in null_fields:
                require(errors, child is None, label + ':must-remain-null')
            if field in ('current_status', 'vacancy_status'):
                require(errors, child == 'not_assessed', label + ':not-assessed')
            if field in ('authority_edges', 'aliases'):
                require(errors, child == [], label + ':must-remain-empty')
            errors.extend(forbidden_assertions(child, label))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            errors.extend(forbidden_assertions(child, prefix + '/' + str(index)))
    return errors


def input_seals(inputs):
    errors = []
    require(errors, set(INPUT_HASHES) == set(INPUT_FILES), 'input:complete-seals-required')
    for name in INPUT_FILES:
        require(errors, sha(HERE / name) == INPUT_HASHES.get(name), 'input:file-seal:' + name)
        require(errors, exact(inputs[name], read(HERE / name)), 'input:object-seal:' + name)
    return errors


def preservation(baseline, check_files=True):
    errors = []
    counts = {'receipts': 0, 'package_files': 0, 'canonical_files': 0}
    old = read(PARENT / 'preservation-baseline.json')
    expected = old['receipts'] + [{
        'path': str((PARENT / 'verification.json').relative_to(ROOT)),
        'sha256': '4b1db8f34ffc6a0fb507c87f8fc48bc96fabaf4eb0c933125a78de4e0a21cc89',
        'files_checked': 11}]
    fields = ('path', 'sha256', 'files_checked')
    require(errors, exact([{k: r[k] for k in fields} for r in baseline['receipts']],
                          [{k: r[k] for k in fields} for r in expected]),
            'preservation:closed-receipt-chain')
    require(errors, baseline['recorded_package_files'] == 364, 'preservation:recorded-count')
    require(errors, exact(baseline['canonical_files'], old['canonical_files']),
            'preservation:closed-canonical-universe')
    expected_catalogue = {'path': str((PARENT / 'catalog.json').relative_to(ROOT)),
                          'sha256': CATALOGUE_SHA, 'descriptions': 642,
                          'templates': 217, 'contexts': 270, 'sources': 663}
    require(errors, exact(baseline['catalogue_baseline'], expected_catalogue),
            'preservation:catalogue-baseline')
    require(errors, baseline['recorded_on'] == DATE, 'preservation:recording-date')
    if not check_files:
        return errors, counts
    for record in baseline['receipts']:
        path = safe(record['path'])
        require(errors, sha(path) == record['sha256'], 'preservation:receipt-hash:' + record['path'])
        counts['receipts'] += 1
        entries = [r for r in read(path)['files'] if safe(r['path']).parent == path.parent]
        require(errors, len(entries) == record['files_checked'],
                'preservation:receipt-file-count:' + record['path'])
        for entry in entries:
            require(errors, sha(safe(entry['path'])) == entry['sha256'],
                    'preservation:package-file:' + entry['path'])
            counts['package_files'] += 1
    for record in baseline['canonical_files']:
        require(errors, sha(safe(record['path'])) == record['sha256'],
                'preservation:canonical-file:' + record['path'])
        counts['canonical_files'] += 1
    require(errors, counts == {'receipts': 25, 'package_files': 364, 'canonical_files': 5},
            'preservation:actual-counts')
    require(errors, sha(PARENT / 'catalog.json') == CATALOGUE_SHA, 'preservation:catalogue-hash')
    return errors, counts


def validate_scope(scope):
    errors = []
    checks = {'schema_version': '0.1.0', 'recorded_on': DATE,
              'status': 'research_authorized_decisions_pending',
              'recommendation_actor': ACTOR, 'approval_actor': None,
              'institutions': INSTITUTIONS, 'inherited_sa_comparisons': COMPARISONS,
              'head_contexts': HEADS, 'unchanged_holds': ['R10', 'R11'],
              'boundaries': BOUNDARIES}
    for field, expected in checks.items():
        require(errors, exact(scope.get(field), expected), 'scope:' + field)
    selection = scope['candidate_selection']
    require(errors, selection['maximum_per_institution'] == 6, 'scope:candidate-budget')
    require(errors, nonempty(selection['new_role_from_chart_requires']) and
            'visual inspection' in selection['new_role_from_chart_requires'], 'scope:chart-visual-rule')
    for field in ('authorization', 'source_time_rule', 'legacy_qualifier_caution'):
        require(errors, nonempty(scope.get(field)), 'scope:' + field)
    return errors


def validate_historical(historical):
    errors = []
    for field, expected in {'recorded_on': DATE, 'holders_retained': False,
                             'catalogue_changed': False, 'identity_cases_decided': 0,
                             'approval_status': 'pending_user_review'}.items():
        require(errors, exact(historical.get(field), expected), 'historical:' + field)
    sources = historical['sources']
    require(errors, [s['id'] for s in sources] == ['hist-sa-dpc-2025', 'hist-sa-dtf-2025'],
            'historical:closed-source-universe')
    routes = ['https://www.dpc.sa.gov.au/resources-and-publications/annual-reports/2024-25-annual-report/overview-about-the-agency',
              'https://www.treasury.sa.gov.au/about/Corporate-publications/annual-reports-html/annual-report-2024-25']
    for index, source in enumerate(sources):
        for field, expected in {'url': routes[index], 'access_state': 'html_read', 'method': 'web',
                                 'attempted_on': DATE, 'read_on': DATE,
                                 'supports_position_ids': COMPARISONS[index * 3:index * 3 + 3]}.items():
            require(errors, exact(source.get(field), expected), 'historical:source:' + str(index) + ':' + field)
        require(errors, len(source['date_observations']) == 1 and
                source['date_observations'][0]['kind'] == 'executive_team_as_at' and
                source['date_observations'][0]['value'] == '2025-06-30', 'historical:as-at-date')
        for field in ('locator', 'finding', 'limits'):
            require(errors, nonempty(source.get(field)), 'historical:source:' + str(index) + ':' + field)
    qualifier = historical['qualifier_observation']
    for field, expected in {'position_id': 'gpo-0247', 'source_id': 'hist-sa-dtf-2025',
                             'published_role_text': 'Deputy Under Treasurer** and Chief Operating Officer',
                             'footnote': '** Acting', 'applied': False, 'identity_outcome': None}.items():
        require(errors, exact(qualifier.get(field), expected), 'historical:qualifier:' + field)
    for field in ('qualifier_scope', 'inherited_treatment', 'proposed_treatment'):
        require(errors, nonempty(qualifier.get(field)), 'historical:qualifier:' + field)
    return errors


def pointer(document, value):
    if value == '':
        return document
    if not isinstance(value, str) or not value.startswith('/'):
        raise ValueError('invalid JSON pointer')
    for part in value[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def evidence_refs(refs, inputs, errors, label, check_files):
    require(errors, isinstance(refs, list) and bool(refs), label + ':evidence-required')
    allowed = ('historical-comparison.json', 'research-sa.json', 'research-nt.json')
    for ref in refs:
        require(errors, set(ref) == {'file', 'pointer', 'sha256'}, label + ':evidence-fields')
        name = ref['file']
        if name not in allowed:
            errors.append(label + ':evidence-file')
            continue
        require(errors, nonempty(ref['pointer']) and ref['pointer'].startswith('/'),
                label + ':evidence-pointer')
        require(errors, len(ref['sha256']) == 64 and all(c in '0123456789abcdef' for c in ref['sha256']),
                label + ':evidence-digest-format')
        if check_files:
            require(errors, sha(HERE / name) == ref['sha256'], label + ':evidence-digest')
        item = pointer(inputs[name], ref['pointer'])
        require(errors, isinstance(item, dict) and bool(item), label + ':evidence-object')


def validate_recommendations(document, inputs, check_files):
    errors = []
    expected_boundaries = {key: value for key, value in BOUNDARIES.items()
                           if key not in ('catalogue_descriptions', 'new_position_ids_allocated')}
    checks = {'schema_version': '0.1.0', 'recorded_on': DATE, 'status': 'pending_user_review',
              'review_completion': 'partial_visual_evidence_blocked',
              'recommendation_actor': ACTOR, 'approval_actor': None, 'catalogue_baseline': 642,
              'unchanged_holds': ['R10', 'R11'], 'boundaries': expected_boundaries}
    for field, expected in checks.items():
        require(errors, exact(document.get(field), expected), 'recommendations:' + field)
    require(errors, document['candidate_proposals'] == [], 'recommendations:no-chart-candidates-without-visual-read')
    decisions = document['decisions']
    require(errors, [r['id'] for r in decisions] == [f'C{i}' for i in range(1, 11)],
            'recommendations:closed-decision-universe')
    targets = COMPARISONS + [row['key'] for row in INSTITUTIONS]
    for index, row in enumerate(decisions):
        label = 'recommendation:' + row['id']
        checks = {'target_kind': 'inherited_comparison' if index < 6 else 'institution_chart_task',
                  'target_id': targets[index], 'decision_status': 'pending_user_review',
                  'applied': False, 'identity_outcome': None,
                  'recommendation': 'retain_chart_reconciliation_hold' if index < 6 else 'retain_visual_inspection_hold',
                  'institution_key': INSTITUTIONS[index // 3]['key'] if index < 6 else targets[index]}
        for field, expected in checks.items():
            require(errors, exact(row.get(field), expected), label + ':' + field)
        for field in ('recommendation', 'justification', 'remaining_limits'):
            require(errors, nonempty(row.get(field)), label + ':' + field)
        require(errors, isinstance(row['candidate_ids'], list) and
                len(row['candidate_ids']) == len(set(row['candidate_ids'])), label + ':unique-candidate-refs')
        require(errors, row['candidate_ids'] == [], label + ':no-chart-candidate-refs')
        evidence_refs(row['evidence_refs'], inputs, errors, label, check_files)
        if index < 6:
            expected = [('research-sa.json', '/reconciliation_rows/' + str(index)),
                        ('historical-comparison.json', '/sources/' + str(index // 3))]
            if index == 3:
                expected += [('historical-comparison.json', '/qualifier_observation')]
            require(errors, row['title'] == inputs['research-sa.json']['reconciliation_rows'][index]['inherited_title'],
                    label + ':inherited-title')
        else:
            name = 'research-sa.json' if index < 8 else 'research-nt.json'
            offset = (index - 6) % 2
            source_indices = [0, 1] if offset == 0 else ([2, 3] if index == 7 else list(range(2, 7)))
            expected = [(name, '/institution_findings/' + str(offset))] + [
                (name, '/sources/' + str(i)) for i in source_indices]
        expected = [{'file': name, 'pointer': ptr, 'sha256': INPUT_HASHES[name]} for name, ptr in expected]
        require(errors, exact(row['evidence_refs'], expected), label + ':scoped-evidence-links')
    return errors


def validate_sources(sources, territory):
    errors = []
    ids = [s['id'] for s in sources]
    require(errors, bool(ids) and len(ids) == len(set(ids)), territory + ':unique-source-ids')
    for source in sources:
        label = territory + ':source:' + source['id']
        url = urlparse(source['url'])
        require(errors, url.scheme == 'https' and url.hostname is not None and
                url.hostname.endswith('.' + territory.lower() + '.gov.au'), label + ':official-url')
        require(errors, source['attempted_on'] == DATE, label + ':attempt-date')
        state = source['access_state']
        require(errors, state in ('html_read', 'pdf_text_read', 'pdf_text_read_visual_unverified', 'discovery_only',
                                 'metadata_read', 'unavailable'), label + ':access-state')
        require(errors, source['read_on'] == (DATE if state in ('html_read', 'pdf_text_read', 'pdf_text_read_visual_unverified', 'metadata_read')
                                             else None), label + ':read-date')
        for field in ('title', 'publisher', 'method', 'locator'):
            require(errors, nonempty(source.get(field)), label + ':' + field)
        require(errors, nonempty(source['limits']) if territory == 'SA' else
                isinstance(source['limits'], list) and bool(source['limits']) and
                all(nonempty(item) for item in source['limits']), label + ':limits')
        require(errors, isinstance(source['attempts'], list) and bool(source['attempts']), label + ':attempt-log')
        # All chart visuals in this packet failed. A readable PDF text layer is
        # not a visual receipt and cannot be promoted merely by changing state.
        if territory == 'SA':
            require(errors, source['visual_inspected_on'] is None, label + ':no-visual-inspection')
            dates = source['source_date_observations']
        else:
            inspection = source['visual_inspection']
            require(errors, isinstance(inspection, dict) and inspection['completed'] is False, label + ':visual-record')
            if state != 'html_read':
                require(errors, inspection['pages_claimed'] == [] and inspection['source_sha256'] is None and
                        inspection['local_pdf_path'] is None, label + ':no-pdf-visual-or-binary-receipt')
            dates = source['document_date_observations']
        require(errors, isinstance(dates, list), label + ':date-observations')
        for observation in dates:
            require(errors, isinstance(observation, dict) and bool(observation), label + ':date-observation')
        for field in ('holder', 'valid_from', 'valid_to', 'canonical_entity_id'):
            require(errors, source.get(field) is None, label + ':no-' + field)
    return errors


def validate_research(sa, nt, catalogue):
    errors = []
    for field, expected in {'schema_version': '0.1.0', 'recorded_on': DATE,
                             'status': 'partial_research_visual_inspection_blocked'}.items():
        require(errors, exact(sa.get(field), expected), 'SA:' + field)
    for field, expected in {'package_id': HERE.name, 'review_date': DATE,
                             'status': 'partial_visual_review_blocked'}.items():
        require(errors, exact(nt.get(field), expected), 'NT:' + field)
    expected_nt_constraints = {'research_only': True, 'approval_status': 'pending_user_review',
                              'new_position_ids_allocated': False, 'holders_retained': False,
                              'contact_details_retained': False, 'catalogue_changed': False,
                              'identity_changes': False, 'authority_edges_added': False,
                              'database_writes': False, 'outreach': False, 'mcp_deployment': False,
                              'unchanged_holds': ['R10', 'R11']}
    require(errors, exact(nt['constraints'], expected_nt_constraints), 'NT:constraints')
    require(errors, sa['applied'] is False and nt['applied'] is False, 'research:not-applied')
    require(errors, sa['candidates'] == [] and nt['candidates'] == [], 'research:no-uninspected-chart-candidates')
    require(errors, sa['visual_receipts'] == [], 'SA:no-visual-receipts')
    errors.extend(validate_sources(sa['sources'], 'SA'))
    errors.extend(validate_sources(nt['sources'], 'NT'))
    require(errors, [s['id'] for s in sa['sources']] == [s[0] for s in SA_SOURCES],
            'SA:closed-source-universe')
    for source, expected in zip(sa['sources'], SA_SOURCES):
        label = 'SA:source:' + source['id']
        require(errors, source['url'] == expected[1] and source['access_state'] == expected[2], label + ':source-contract')
        dates = source['source_date_observations']
        require(errors, len(dates) == 1 and dates[0]['kind'] == expected[3] and
                dates[0]['date'] == expected[4] and dates[0]['not_position_validity'] is True,
                label + ':scoped-document-date')
        for attempt in source['attempts']:
            require(errors, attempt['on'] == DATE and nonempty(attempt['method']) and
                    nonempty(attempt['result']), label + ':attempt-fields')
        if source['access_state'] == 'pdf_text_read':
            require(errors, source['binary_downloaded'] is False and source['sha256'] is None and
                    source['complete_pages_visually_inspected'] == [], label + ':no-pdf-visual-or-binary-receipt')
    expected_sa_boundary = {key: value for key, value in BOUNDARIES.items() if key != 'catalogue_descriptions'}
    expected_sa_boundary.update(validity_dates_inferred=False, unchanged_holds=['R10', 'R11'])
    require(errors, exact(sa['boundary'], expected_sa_boundary), 'SA:boundary')
    require(errors, [s['id'] for s in nt['sources']] == [s[0] for s in NT_SOURCES],
            'NT:closed-source-universe')
    for source, expected in zip(nt['sources'], NT_SOURCES):
        label = 'NT:source:' + source['id']
        require(errors, source['url'] == expected[1] and source['access_state'] == expected[2], label + ':source-contract')
        dates = source['document_date_observations']
        if expected[3] is None:
            require(errors, dates == [], label + ':no-date-established')
        else:
            require(errors, len(dates) == 1 and dates[0]['kind'] == expected[3] and
                    exact(dates[0]['value'], expected[4]) and nonempty(dates[0]['basis']),
                    label + ':scoped-document-date')
        for attempt in source['attempts']:
            require(errors, nonempty(attempt['method']) and nonempty(attempt['outcome']), label + ':attempt-fields')
    require(errors, [r['source_id'] for r in nt['document_inspections']] ==
            ['sant-nt-s02', 'sant-nt-s04', 'sant-nt-s06'], 'NT:closed-inspection-universe')
    for inspection in nt['document_inspections']:
        require(errors, inspection['completed'] is False and inspection['inspection_date'] is None and
                inspection['attempted_on'] == DATE and inspection['pages_inspected'] == [],
                'NT:incomplete-visual-inspection:' + inspection['source_id'])
    positions = {r['id']: r for r in catalogue['positions']}
    rows = sa['reconciliation_rows']
    require(errors, [r['position_id'] for r in rows] == COMPARISONS, 'SA:closed-comparison-universe')
    source_ids = {r['id'] for r in sa['sources']}
    for row in rows:
        label = 'SA:comparison:' + row['position_id']
        source = positions[row['position_id']]
        checks = {'inherited_title': source['title'], 'identity_status': 'undecided',
                  'review_status': 'pending_user_review', 'applied': False,
                  'proposed_outcome': 'retain_historical_record_and_hold_chart_reconciliation',
                  'institution_key': 'sa_premier_cabinet' if source['body_id'] == 'gpb-0122'
                                     else 'sa_treasury_finance'}
        for field, expected in checks.items():
            require(errors, exact(row.get(field), expected), label + ':' + field)
        require(errors, bool(row['evidence_source_ids']) and
                set(row['evidence_source_ids']).issubset(source_ids), label + ':source-links')
        require(errors, isinstance(row['observed_text_only_labels'], list), label + ':text-only-observations')
        require(errors, nonempty(row['rationale']), label + ':rationale')
        require(errors, row['inherited_date'] == '2025-06-30', label + ':historical-date')
        expected_reference = {'path': '../population-batch-19.2026-10-08/catalog.json',
                              'sha256': CATALOGUE_SHA,
                              'pointer': '/positions/' + str(catalogue['positions'].index(source))}
        require(errors, exact(row['inherited_reference'], expected_reference), label + ':inherited-reference')
        if row['position_id'] == 'gpo-0247':
            require(errors, '** Acting' in row['inherited_qualifier'], label + ':acting-qualifier')
    for territory, document, expected in [('SA', sa, INSTITUTIONS[:2]), ('NT', nt, INSTITUTIONS[2:])]:
        findings = document['institution_findings']
        require(errors, [r['institution_key'] for r in findings] == [r['key'] for r in expected],
                territory + ':closed-institution-universe')
        for index, row in enumerate(findings):
            require(errors, row['body_id'] == expected[index]['body_id'], territory + ':institution-body-context')
            if 'candidate_ids' in row:
                require(errors, row['candidate_ids'] == [], territory + ':no-candidate-refs')
            require(errors, bool(row['source_ids']) and set(row['source_ids']).issubset(
                {source['id'] for source in document['sources']}), territory + ':institution-source-links')
            if territory == 'SA':
                require(errors, row['candidate_count'] == 0 and row['status'] == 'chart_visual_hold' and
                        row['review_status'] == 'pending_user_review' and row['applied'] is False,
                        'SA:institution-pending-hold')
            else:
                require(errors, row['jurisdiction'] == 'NT' and row['label'] == expected[index]['label'],
                        'NT:institution-label-and-jurisdiction')
                expected_status = ['held_pending_visual_chart_inspection', 'held_pending_two_period_visual_comparison'][index]
                require(errors, row['status'] == expected_status, 'NT:institution-pending-hold')
                head = row['head_reconciliation']
                head_id = ['gpo-0258', 'gpo-0259'][index]
                require(errors, head['position_id'] == head_id and head['observed_title'] == positions[head_id]['title'] and
                        head['source_ids'] == [['sant-nt-s01'], ['sant-nt-s07']][index] and
                        head['outcome'] == 'same_route_label_corroboration_only' and
                        head['approval_status'] == 'pending_user_review' and head['applied'] is False,
                        'NT:head-label-only:' + head_id)
    return errors


def validate(recommendations=None, sa=None, nt=None, scope=None, historical=None,
             baseline=None, check_files=True):
    errors = []
    counts = {'preservation_checked': check_files, 'applied_descriptions': 0}
    try:
        scope = supplied(scope, 'scope.json')
        baseline = supplied(baseline, 'preservation-baseline.json')
        historical = supplied(historical, 'historical-comparison.json')
        sa = supplied(sa, 'research-sa.json')
        nt = supplied(nt, 'research-nt.json')
        recommendations = supplied(recommendations, 'recommendations.json')
        inputs = dict(zip(INPUT_FILES, (scope, baseline, historical, sa, nt, recommendations)))
        if check_files:
            errors.extend(input_seals(inputs))
        for name in ('historical-comparison.json', 'research-sa.json', 'research-nt.json', 'recommendations.json'):
            errors.extend(forbidden_assertions(inputs[name], name))
        errors.extend(validate_scope(scope))
        errors.extend(validate_historical(historical))
        errors.extend(validate_recommendations(recommendations, inputs, check_files))
        preserved_errors, counts['preservation'] = preservation(baseline, check_files)
        errors.extend(preserved_errors)
        catalogue = read(PARENT / 'catalog.json')
        for field, expected in {'positions': 642, 'role_types': 217, 'bodies': 270, 'sources': 663}.items():
            require(errors, len(catalogue[field]) == expected, 'catalogue:count:' + field)
        errors.extend(validate_research(sa, nt, catalogue))
        counts['catalogue_descriptions'] = len(catalogue['positions'])
        ledger = read(PARENT / 'application-ledger.json')
        holds = [r for r in ledger['decisions'] if r['decision_id'] in ('R10', 'R11')]
        require(errors, len(holds) == 2 and all(r['decision'] == 'retain_hold' and
                r['new_position_id'] is None and r['catalogue_record_created'] is False for r in holds),
                'catalogue:unchanged-r10-r11-holds')
        counts['source_access_states'] = dict(Counter(s['access_state'] for s in
                                                     historical['sources'] + sa['sources'] + nt['sources']))
        counts['institutions'] = len(sa['institution_findings']) + len(nt['institution_findings'])
        counts['sa_comparisons'] = len(sa['reconciliation_rows'])
        counts['recommendations'] = len(recommendations['decisions'])
        counts['candidate_proposals'] = len(recommendations['candidate_proposals'])
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--semantic-only', action='store_true',
                        help='Skip release input and historical-file seals; not a release receipt.')
    args = parser.parse_args()
    result = validate(check_files=not args.semantic_only)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
