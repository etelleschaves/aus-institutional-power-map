"""Read-only gate for eleven pending deferred-role research recommendations.

This validates a bounded research packet, not office truth or user approval.
There is deliberately no application, catalogue-write or database entry point.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATE = '2026-10-07'
INPUT_HASHES = {
    'recommendations.json': 'c49c6554bb5cb6c4b1b7c7defcbfa5c9067234ae9268fcd662d47bcaa3e241f9',
    'sources.json': '6b97d9e990022e2baf892876a27fa5f0c73a6222da6578aaf5e4f13098e5aaf9',
    'preservation-baseline.json': '65eb92843a9eb0e44dfd2f61f8049d02525c4c8fa6770362f95672d97416e73e',
}
AREA = 'power-map/13-government-positions/'
CATALOGUE = AREA + 'population-batch-18.2026-10-07/catalog.json'
CATALOGUE_SHA = '3a6fcc161f339c097dea9eab8488371547fab2acca76eb43612d8eea90655bd8'
ORIGINS = {
    'ministry': ('../population-batch-16.2026-10-07/research-ministry.json',
                '97d9fae9fa14eb5a5ba654dd7e9f3a3b6a22b70d71a78e35e35803fa5b11871f'),
    'shadow': ('../population-batch-17.2026-10-07/shadow-research.json',
              'fc45151ddcc80282cbea75bced94364a44ebbbf7fe2a5c92ac7544a03a193f3a'),
    'committee': ('../population-batch-16.2026-10-07/research-committees.json',
                 'da44d6a6007290a3639b8441e95692f643ebf7cd73e7598170fbfc9236d0070f'),
}
# Exact research units: R11 is a selected category, not a frozen title occurrence.
TARGETS = [
    ('R1', 'b16-ministry-observation-004', 'Vice-President of the Executive Council', 'ministry', '/observations/3', 'proposed_federal_executive_council', 'executive_council_vice_president'),
    ('R2', 'b16-ministry-observation-005', 'Manager of Government Business in the Senate', 'ministry', '/observations/4', 'gpb-0003', 'house_leader'),
    ('R3', 'b16-ministry-observation-018', 'Leader of the Government in the Senate', 'ministry', '/observations/17', 'gpb-0003', 'house_leader'),
    ('R4', 'b16-ministry-observation-020', 'Deputy Leader of the Government in the Senate', 'ministry', '/observations/19', 'gpb-0003', 'deputy_house_leader'),
    ('R5', 'b16-ministry-observation-040', 'Leader of the House', 'ministry', '/observations/39', 'gpb-0004', 'house_leader'),
    ('R6', 'b16-ministry-observation-048', 'Deputy Leader of the House', 'ministry', '/observations/47', 'gpb-0004', 'deputy_house_leader'),
    ('R7', 'b17-st-058', 'Shadow Minister for Defence Industry', 'shadow', '/table_occurrences/57', 'gpb-0269', 'shadow_minister'),
    ('R8', 'b17-st-059', 'Shadow Minister for Defence Personnel', 'shadow', '/table_occurrences/58', 'gpb-0269', 'shadow_minister'),
    ('R9', 'b17-st-081', 'Shadow Minister for Choice in Childcare and Early Learning', 'shadow', '/table_occurrences/80', 'gpb-0269', 'shadow_minister'),
    ('R10', 'b17-st-035', 'Shadow Assistant Treasurer', 'shadow', '/table_occurrences/34', 'gpb-0269', None),
    ('R11', 'au_senate_economics_references_committee', 'Secretary role associated with the Economics References Committee', 'committee', '/selections/1', 'gpb-0267', 'parliament_committee_secretary'),
]
EVIDENCE = {
    'R1': [('dr-s01', 'exact_dated_label'), ('dr-s02', 'distinct_context_and_role_classification'), ('dr-s03', 'supplementary_edition_specific_description')],
    'R2': [('dr-s01', 'exact_dated_label'), ('dr-s04', 'chamber_business_classification'), ('dr-s06', 'later_label_and_chamber_corroboration')],
    'R3': [('dr-s01', 'exact_dated_label'), ('dr-s06', 'later_label_and_chamber_corroboration')],
    'R4': [('dr-s01', 'exact_dated_deputy_label'), ('dr-s06', 'later_deputy_label_and_chamber_corroboration')],
    'R5': [('dr-s01', 'exact_dated_label'), ('dr-s04', 'house_business_classification')],
    'R6': [('dr-s01', 'exact_dated_deputy_label'), ('dr-s05', 'deputy_assistance_classification')],
    'R7': [('dr-s14', 'frozen_variant_reconciliation_recheck'), ('dr-s07', 'exact_separate_description'), ('dr-s09', 'correlated_index_structure'), ('dr-s15', 'parliamentary_opposition_context')],
    'R8': [('dr-s14', 'frozen_variant_reconciliation_recheck'), ('dr-s08', 'exact_separate_description'), ('dr-s09', 'correlated_index_structure'), ('dr-s15', 'parliamentary_opposition_context')],
    'R9': [('dr-s14', 'historical_conflicting_wording'), ('dr-s10', 'exact_dated_learning_label'), ('dr-s15', 'parliamentary_opposition_context')],
    'R10': [('dr-s14', 'exact_published_label'), ('dr-s13', 'later_label_corroboration'), ('dr-s11', 'mixed_directory_category'), ('dr-s12', 'older_detail_observation')],
    'R11': [('dr-s16', 'shared_contact_context_only'), ('dr-s17', 'shared_contact_context_only'), ('dr-s18', 'historical_secretary_label_only'), ('dr-s19', 'recent_report_discovery_only')],
}
SOURCE_IDS = [f'dr-s{i:02d}' for i in range(1, 20)] + [f'dr-f{i:02d}' for i in range(1, 8)]
SOURCE_URLS = {
    'dr-s01': 'https://www.pmc.gov.au/resources/ministry-list-1-july-2025',
    'dr-s02': 'https://www.aph.gov.au/About_Parliament/House_of_Representatives/Powers_practice_and_procedure/Practice7/HTML/Chapter2/Federal_Executive_Council',
    'dr-s03': 'https://www.pmc.gov.au/sites/default/files/resource/download/executive-council-handbook-2021.pdf',
    'dr-s04': 'https://www.aph.gov.au/About_Parliament/House_of_Representatives/Powers_practice_and_procedure/Practice7/HTML/Chapter2/The%20Ministry',
    'dr-s05': 'https://www.aph.gov.au/About%20Parliament/House%20of%20Representatives/Powers%20practice%20and%20procedure/Practice7/HTML/Chapter2/7chap02_2_7.html#_ftn111',
    'dr-s06': 'https://www.aph.gov.au/Senators_and_Members/Contacting_Senators_and_Members/List_of_Senators',
    'dr-s07': 'https://www.directory.gov.au/commonwealth-parliament/shadow-ministers/shadow-minister-defence-industry',
    'dr-s08': 'https://www.directory.gov.au/commonwealth-parliament/shadow-ministers/shadow-minister-defence-personnel',
    'dr-s09': 'https://www.directory.gov.au/commonwealth-parliament/shadow-ministers',
    'dr-s10': 'https://senatormattosullivan.com.au/families-need-more-choice-not-just-more-childcare/',
    'dr-s11': 'https://www.directory.gov.au/commonwealth-parliament/shadow-assistant-ministers',
    'dr-s12': 'https://www.directory.gov.au/commonwealth-parliament/shadow-assistant-ministers/shadow-assistant-treasurer',
    'dr-s13': 'https://www.liberal.org.au/2026/03/16/appointments-to-shadow-ministry',
    'dr-s14': 'https://www.liberal.org.au/2026/02/17/shadow-ministerial-arrangements',
    'dr-s15': 'https://peo.gov.au/understand-our-parliament/parliament-and-its-people/people-in-parliament/ministers-and-shadow-ministers',
    'dr-s16': 'https://www.aph.gov.au/Parliamentary_Business/Committees/Senate/Economics',
    'dr-s17': 'https://www.aph.gov.au/Parliamentary_Business/Committees/Senate/Economics/Mortgage',
    'dr-s18': 'https://www.aph.gov.au/Parliamentary_Business/Committees/Senate/Economics/Creditfinancialservices/Report/a01',
    'dr-s19': 'https://www.aph.gov.au/Parliamentary_Business/Tabled_Documents/16072',
    'dr-f04': 'https://www.aph.gov.au/DocumentStore.ashx?hearingid=31390&submissions=false',
    'dr-f05': 'https://www.aph.gov.au/Senators_and_Members/Members/Shadow_Ministry',
}
SOURCE_URLS.update({failed: SOURCE_URLS[read_id] for failed, read_id in [
    ('dr-f01', 'dr-s02'), ('dr-f02', 'dr-s16'), ('dr-f03', 'dr-s10'),
    ('dr-f06', 'dr-s06'), ('dr-f07', 'dr-s03')]})
DATES = {
    'dr-s01': [('document_as_at', '2025-07-01')], 'dr-s03': [('edition_year', '2021')],
    'dr-s06': [('document_as_at', '2026-08-28')], 'dr-s07': [('page_updated', '2026-04-29')],
    'dr-s08': [('page_updated', '2026-04-29')], 'dr-s10': [('publication_date', '2026-09-23')],
    'dr-s12': [('page_updated', '2025-06-05')], 'dr-s13': [('publication_date', '2026-03-16')],
    'dr-s14': [('publication_date', '2026-02-17')], 'dr-s17': [('inquiry_referred', '2026-09-15')],
    'dr-s18': [('membership_context', '2018-12-06')], 'dr-s19': [('tabled_date', '2026-04-28')],
}
BROWSER_IDS = {'dr-s02', 'dr-s04', 'dr-s05', 'dr-s06', 'dr-s10', 'dr-s16', 'dr-s17', 'dr-s19'}
GUARDS = {'identity_status': 'provisional', 'current_status': 'not_assessed',
          'vacancy_status': 'not_assessed', 'valid_from': None, 'valid_to': None,
          'capacity': None, 'holder': None, 'canonical_entity_id': None,
          'aliases_approved': [], 'identity_cases_approved': 0}
BOUNDARIES = {'catalogue_changed': False, 'canonical_changed': False, 'holders_retained': False,
              'identity_cases_decided': 0, 'aliases_approved': False, 'authority_edges_added': False,
              'database_writes': False, 'outreach': 'prohibited', 'mcp_deployment': False,
              'population_applied': False}
RECEIPT_FOLDERS = ['spine.v0.1.0'] + [f'population-batch-{i:02d}.2026-10-05' for i in range(2, 11)] + [f'population-batch-{i:02d}.2026-10-07' for i in range(11, 17)] + ['coverage-foundations.2026-10-07', 'coverage-checkpoint.2026-10-07', 'identity-review.2026-10-07', 'identity-implementation.2026-10-07', 'population-batch-17.2026-10-07', 'review-application.2026-10-07', 'population-batch-18.2026-10-07']
CANONICAL_PATHS = ['power-map/01-ontology/' + p for p in ['Canonical_glossary.md', 'controlled-vocabulary.v0.2.0.json', 'schemas/entity.schema.v0.2.0.json', 'schemas/relationship.schema.v0.2.0.json', 'releases/ontology-release.v0.3.0.json']]


def obj(properties, optional=()):
    return {'type': 'object', 'properties': properties,
            'required': [p for p in properties if p not in optional], 'additionalProperties': False}


def const(value):
    return {'const': value}


def arr(items):
    return {'type': 'array', 'items': items}


TEXT = {'type': 'string', 'minLength': 1}
HASH = {'type': 'string', 'pattern': '^[a-f0-9]{64}$'}
REF = obj({'file': TEXT, 'sha256': HASH, 'pointer': TEXT})
PROPOSAL = obj({
    'id': TEXT, 'origin_id': TEXT, 'origin_ref': REF, 'title': TEXT,
    'recommendation': {'enum': ['propose_description', 'continue_hold']},
    'decision_status': const('pending_user_review'), 'applied': const(False),
    'proposed_position_id': const(None), 'proposed_context': TEXT,
    'proposed_role_template': {'type': ['string', 'null']},
    'evidence': arr(obj({'source_id': TEXT, 'claim_scope': TEXT})),
    'justification': TEXT, 'remaining_limits': TEXT,
    'record_guards': obj({k: const(v) for k, v in GUARDS.items()}),
})
TEMPLATE = obj({'id': TEXT, 'label': TEXT, 'family_id': TEXT,
                'status': const('proposed_unapproved'), 'depends_on': arr(TEXT), 'existence_rule': TEXT})
CONTEXT = obj({'id': const('proposed_federal_executive_council'), 'label': const('Federal Executive Council'),
               'jurisdiction_id': const('AU'), 'context_kind': const('institutional_context'),
               'status': const('proposed_unapproved'), 'depends_on': const(['R1']),
               'source_ids': const(['dr-s01', 'dr-s02']), 'canonical_entity_id': const(None), 'limits': TEXT})
RECOMMENDATIONS_SCHEMA = obj({
    'schema_version': const('0.1.0'), 'recorded_on': const(DATE),
    'status': const('research_complete_pending_user_decisions'),
    'recommendation_actor': obj({'kind': const('assistant'), 'role': const('P'), 'human_review_claimed': const(False)}),
    'approval_actor': const(None), 'scope': TEXT, 'catalogue_baseline': const(633),
    'proposals': arr(PROPOSAL), 'proposed_templates': arr(TEMPLATE), 'proposed_contexts': arr(CONTEXT),
    'conditional_effect': obj({'new_descriptions_if_R1_to_R9_approved': const(9),
        'descriptions_after_application': const(642), 'new_templates_if_approved': const(2),
        'new_contexts_if_approved': const(1), 'continuing_holds': const(['R10', 'R11']), 'condition': TEXT}),
    'boundaries': obj({k: const(v) for k, v in BOUNDARIES.items()}),
})
SOURCE_SCHEMA = obj({'schema_version': const('0.1.0'), 'observed_on': const(DATE), 'scope': TEXT,
    'holders_retained': const(False), 'observations': arr(obj({
        'id': TEXT, 'title': TEXT, 'url': {'type': 'string', 'format': 'uri', 'pattern': '^https://'},
        'access_state': {'enum': ['html_read', 'pdf_text_read', 'metadata_read', 'unavailable']},
        'method': {'enum': ['web', 'ordinary_browser', 'web_pdf_text', 'web_or_direct_download']},
        'attempted_on': const(DATE), 'read_on': {'enum': [DATE, None]}, 'locator': TEXT,
        'claim_summary': TEXT, 'date_observations': arr(obj({'kind': {'enum': [
            'document_as_at', 'edition_year', 'page_updated', 'publication_date', 'inquiry_referred',
            'membership_context', 'tabled_date']}, 'value': TEXT})), 'limits': TEXT,
    }))})
BASELINE_SCHEMA = obj({'recorded_on': const(DATE), 'scope': TEXT,
    'receipts': arr(obj({'path': TEXT, 'sha256': HASH, 'files_checked': {'type': 'integer', 'minimum': 1},
        'failures': const([])}, optional=('failures',))),
    'recorded_package_files': const(347), 'canonical_files': arr(obj({'path': TEXT, 'sha256': HASH})),
    'catalogue_baseline': obj({'path': const(CATALOGUE), 'sha256': const(CATALOGUE_SHA),
        'descriptions': const(633), 'templates': const(215), 'contexts': const(269), 'sources': const(652)}),
    'navigation_before': obj({'path': const(AREA + 'README.md'), 'sha256': HASH}),
})


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe(path):
    target = (ROOT / path).resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError('dependency outside repository')
    return target


def pointer(data, value):
    for part in value.split('/')[1:]:
        part = part.replace('~1', '/').replace('~0', '~')
        data = data[int(part)] if isinstance(data, list) else data[part]
    return data


def schema_errors(data, schema, label):
    return [f'{label}:schema:{e.json_path}: {e.message}' for e in
            Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data)]


def validate_recommendations(data, sources, check_files):
    errors = []
    rows = data['proposals']
    if [r['id'] for r in rows] != [t[0] for t in TARGETS]:
        errors.append('recommendations:exact-eleven-question-universe')
    by_id = {s['id']: s for s in sources['observations']}
    for row, target in zip(rows, TARGETS):
        rid, origin_id, title, kind, origin_pointer, context, template = target
        origin_file, origin_sha = ORIGINS[kind]
        expected = {'id': rid, 'origin_id': origin_id, 'title': title,
                    'origin_ref': {'file': origin_file, 'sha256': origin_sha, 'pointer': origin_pointer},
                    'proposed_context': context, 'proposed_role_template': template,
                    'recommendation': 'continue_hold' if rid in ('R10', 'R11') else 'propose_description'}
        for key, value in expected.items():
            if row[key] != value:
                errors.append(f'{rid}:bounded-target:{key}')
        if row['evidence'] != [{'source_id': sid, 'claim_scope': scope} for sid, scope in EVIDENCE[rid]]:
            errors.append(f'{rid}:exact-scoped-evidence-dependencies')
        for evidence in row['evidence']:
            source = by_id.get(evidence['source_id'])
            if source is None:
                errors.append(f'{rid}:unknown-source')
            elif source['access_state'] == 'unavailable':
                errors.append(f'{rid}:failed-retrieval-cannot-support-claim')
            elif source['access_state'] == 'metadata_read' and evidence['claim_scope'] != 'recent_report_discovery_only':
                errors.append(f'{rid}:metadata-cannot-support-title')
            elif source['access_state'] == 'pdf_text_read' and evidence['claim_scope'] != 'supplementary_edition_specific_description':
                errors.append(f'{rid}:pdf-text-support-is-selected-and-supplementary')
        if rid in ('R7', 'R8', 'R9') and 'scoped' not in row['remaining_limits'].lower():
            errors.append(f'{rid}:variant-exception-must-remain-scoped')
        if check_files:
            path = (HERE / origin_file).resolve()
            if sha(path) != origin_sha:
                errors.append(f'{rid}:frozen-origin-hash')
            origin = pointer(read(path), origin_pointer)
            if rid != 'R11':
                if origin['id'] != origin_id or origin['title'] != title or not origin['disposition'].startswith('deferred'):
                    errors.append(f'{rid}:frozen-origin-label-or-disposition')
            elif (origin['selection_key'] != origin_id or origin['selected_context'] != 'Economics References Committee'
                  or origin['chamber_context'] != 'Senate' or origin['jurisdiction'] != 'AU'
                  or origin['disposition'] != 'sampled_two_selected_role_types_secretary_deferred'
                  or not any(r['role_type_id'] == 'parliament_committee_secretary' and r['status'] == 'deferred'
                             and r['absence_inferred'] is False for r in origin['deferred_roles'])):
                errors.append('R11:frozen-category-selection-not-title-occurrence')
    templates = data['proposed_templates']
    expected_templates = [('executive_council_vice_president', 'Vice-President of an Executive Council', 'political_executive', ['R1']),
                          ('deputy_house_leader', 'Deputy parliamentary government leader or chamber-business manager', 'parliament_membership', ['R4', 'R6'])]
    if len(templates) != 2:
        errors.append('templates:exact-two-proposals')
    for row, target in zip(templates, expected_templates):
        if (row['id'], row['label'], row['family_id'], row['depends_on']) != target:
            errors.append('templates:bounded-mapping')
        if ('Requires a read primary ' not in row['existence_rule'] or 'source ' not in row['existence_rule']
                or 'No ' not in row['existence_rule']):
            errors.append('templates:positive-evidence-and-negative-boundaries')
    if len(data['proposed_contexts']) != 1:
        errors.append('contexts:exact-one-proposal')
    if check_files:
        catalogue = read(safe(CATALOGUE))
        role_ids = {r['id'] for r in catalogue['role_types']}
        body_ids = {r['id'] for r in catalogue['bodies']}
        if {r['id'] for r in templates} & role_ids:
            errors.append('templates:already-in-catalogue')
        if any(t[6] not in role_ids for t in TARGETS if t[6] not in (None, 'executive_council_vice_president', 'deputy_house_leader')):
            errors.append('templates:missing-reused-template')
        if any(t[5] not in body_ids for t in TARGETS if t[5] != 'proposed_federal_executive_council'):
            errors.append('contexts:missing-reused-context')
    return errors


def validate_sources(data):
    errors = []
    if [r['id'] for r in data['observations']] != SOURCE_IDS:
        errors.append('sources:exact-unique-observation-universe')
    for source in data['observations']:
        sid = source['id']
        if source['url'] != SOURCE_URLS.get(sid):
            errors.append(f'{sid}:exact-source-url-dependency')
        failed = sid.startswith('dr-f')
        expected_state = 'unavailable' if failed else 'pdf_text_read' if sid == 'dr-s03' else 'metadata_read' if sid == 'dr-s19' else 'html_read'
        expected_method = 'web_or_direct_download' if failed else 'web_pdf_text' if sid == 'dr-s03' else 'ordinary_browser' if sid in BROWSER_IDS else 'web'
        if source['access_state'] != expected_state or source['method'] != expected_method:
            errors.append(f'{sid}:exact-read-state-and-method')
        if source['read_on'] != (None if failed else DATE):
            errors.append(f'{sid}:read-date-vs-retrieval-state')
        if source['date_observations'] != [{'kind': k, 'value': v} for k, v in DATES.get(sid, [])]:
            errors.append(f'{sid}:exact-source-date-not-role-validity')
        if sid == 'dr-s03':
            required = ['Selected-page extracted text read.', 'Visual screenshots did not yield inspectable pages',
                        'No layout claim, complete-PDF inspection', 'not a PDF', 'Supporting only;']
            if not all(fragment in source['limits'] for fragment in required):
                errors.append('dr-s03:selected-text-only-no-visual-or-full-pdf-claim')
        if sid == 'dr-s19' and not all(fragment in source['limits'] for fragment in ['Discovery metadata only.', 'front-matter read was not verified', 'cannot establish a Secretary role']):
            errors.append('dr-s19:discovery-not-secretary-evidence')
        if failed and ('No substantive read' not in source['limits'] or 'no absence inferred' not in source['limits']):
            errors.append(f'{sid}:failed-retrieval-limit')
    return errors


def preservation(base, check_files=True):
    errors = []
    counts = {'receipts': 0, 'package_files': 0, 'canonical_files': 0}
    expected_receipts = [AREA + p + '/verification.json' for p in RECEIPT_FOLDERS]
    if [r['path'] for r in base['receipts']] != expected_receipts:
        errors.append('preservation:exact-23-receipt-dependencies')
    if [r['path'] for r in base['canonical_files']] != CANONICAL_PATHS:
        errors.append('preservation:exact-five-canonical-dependencies')
    if sum(r['files_checked'] for r in base['receipts']) != 347:
        errors.append('preservation:347-recorded-package-files')
    if not check_files:
        return errors, counts
    for record in base['receipts']:
        receipt_path = safe(record['path'])
        if sha(receipt_path) != record['sha256']:
            errors.append('preservation:receipt-hash:' + record['path'])
        entries = [r for r in read(receipt_path)['files'] if safe(r['path']).parent == receipt_path.parent]
        if len(entries) != record['files_checked'] or len({r['path'] for r in entries}) != len(entries):
            errors.append('preservation:receipt-file-set:' + record['path'])
        for entry in entries:
            if sha(safe(entry['path'])) != entry['sha256']:
                errors.append('preservation:historical-file:' + entry['path'])
            counts['package_files'] += 1
        counts['receipts'] += 1
    for record in base['canonical_files']:
        if sha(safe(record['path'])) != record['sha256']:
            errors.append('preservation:canonical-file:' + record['path'])
        counts['canonical_files'] += 1
    if sha(safe(CATALOGUE)) != CATALOGUE_SHA:
        errors.append('preservation:catalogue-baseline-hash')
    catalogue = read(safe(CATALOGUE))
    if [len(catalogue[k]) for k in ('positions', 'role_types', 'bodies', 'sources')] != [633, 215, 269, 652]:
        errors.append('preservation:catalogue-counts')
    if counts != {'receipts': 23, 'package_files': 347, 'canonical_files': 5}:
        errors.append('preservation:verified-counts')
    return errors, counts


def dependencies(base=None):
    """Exact direct input/origin/receipt/canonical/catalogue dependency set."""
    base = read(HERE / 'preservation-baseline.json') if base is None else base
    paths = [HERE / filename for filename in INPUT_HASHES]
    paths += [(HERE / value[0]).resolve() for value in ORIGINS.values()]
    paths += [safe(r['path']) for r in base['receipts'] + base['canonical_files']]
    paths += [safe(CATALOGUE)]
    return paths


def validate(recommendations=None, sources=None, baseline=None, check_files=True):
    """Validate supplied objects semantically; default additionally verifies file seals.

    check_files=False is for mutation/unit tests, not a release receipt. It still
    enforces the exact closed research universe, evidence scopes and guard fields.
    """
    errors = []
    counts = {}
    try:
        data = read(HERE / 'recommendations.json') if recommendations is None else recommendations
        observations = read(HERE / 'sources.json') if sources is None else sources
        base = read(HERE / 'preservation-baseline.json') if baseline is None else baseline
        for value, schema, label in [(data, RECOMMENDATIONS_SCHEMA, 'recommendations'),
                                     (observations, SOURCE_SCHEMA, 'sources'), (base, BASELINE_SCHEMA, 'baseline')]:
            errors += schema_errors(value, schema, label)
        if errors:
            return {'ok': False, 'errors': errors, 'counts': counts}
        if check_files:
            for filename, expected in INPUT_HASHES.items():
                if sha(HERE / filename) != expected:
                    errors.append('input-file-seal:' + filename)
            for filename, supplied in [('recommendations.json', data), ('sources.json', observations),
                                       ('preservation-baseline.json', base)]:
                # Release checks bind the caller's objects to the sealed packet,
                # including narrative/source locators that schemas cannot judge.
                if json.dumps(supplied, sort_keys=True) != json.dumps(read(HERE / filename), sort_keys=True):
                    errors.append('input-object-seal:' + filename)
        errors += validate_sources(observations)
        errors += validate_recommendations(data, observations, check_files)
        preserved_errors, preserved_counts = preservation(base, check_files)
        errors += preserved_errors
        counts = {'research_questions': len(data['proposals']),
                  'proposed_descriptions': sum(r['recommendation'] == 'propose_description' for r in data['proposals']),
                  'continuing_holds': sum(r['recommendation'] == 'continue_hold' for r in data['proposals']),
                  'proposed_templates': len(data['proposed_templates']), 'proposed_contexts': len(data['proposed_contexts']),
                  'source_observations': len(observations['observations']),
                  'source_access_states': dict(Counter(r['access_state'] for r in observations['observations'])),
                  'catalogue_descriptions': 633, 'conditional_descriptions_if_approved': 642,
                  'applied_descriptions': 0, 'identity_cases_decided': 0, 'direct_dependencies': len(dependencies(base)),
                  'preservation_checked': check_files, 'preservation': preserved_counts}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(not result['ok'])
