"""Read-only gate for the unapplied joint-arrangement and inquiry pilot.

Four joint classes are deferred, not hidden Commonwealth admissions. Three
inquiry descriptions are proposals, not approval or a current establishment.
"""
import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILES = ('scope', 'sources', 'recommendations', 'source-universes', 'gaps', 'preservation-baseline')
OBSERVED = '2026-10-12'
ACTOR = dict(kind='assistant', role='P', human_review_claimed=False)
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652']
BOUNDARIES = dict(catalogue_changed=False, catalogue_descriptions=672, new_position_ids_allocated=False,
                  population_applied=False, holders_retained=False, identity_cases_decided=0,
                  aliases_approved=False, authority_edges_added=False, canonical_changed=False,
                  database_writes=False, outreach='prohibited', mcp_deployment=False)
GUARDS = dict(identity_status='provisional', classification_status='analyst_proposed',
              current_status='not_assessed', vacancy_status='not_assessed', valid_from=None,
              valid_to=None, capacity=None, holder=None, canonical_entity_id=None,
              aliases_approved=[], identity_cases_approved=0)
BASE_PATH = '../population-batch-22.2026-10-11/catalog.json'
BASE_SHA = 'ce9c8f5104c61eb3424d9281b9ddfc734fc20df6445ff529ee3650f8431790e7'
SCHEMA_PATH = 'power-map/13-government-positions/population-batch-16.2026-10-07/schema.json'
SCHEMA_SHA = '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'
# Canonical JSON digest pins the preservation contract independently of its own
# file/hash entries, preventing coordinated replacement and baseline rebasing.
BASELINE_CONTENT_SHA = '6fcb614cc7f9b4297bd9a82114a83d8e2ceb89b81a7408bd5bc854c858a83f1b'
EXPECTED = [
    ('JI1', 'Prime Minister (Chair)', 'national-cabinet', 'intergovernmental_chair', 'ji-s01', ['ji-o01']),
    ('JI2', 'State Premiers and the Territory Chief Ministers', 'national-cabinet', 'intergovernmental_member', 'ji-s01', ['ji-o02']),
    ('JI3', 'Chair of the Ministerial Council', 'basin-council', 'intergovernmental_chair', 'ji-s03', ['ji-o03']),
    ('JI4', 'Minister of each of the Contracting Governments', 'basin-council', 'intergovernmental_member', 'ji-s03', ['ji-o04']),
    ('JI5', 'Royal Commissioner', 'robodebt', 'royal_commissioner', 'ji-s04', ['ji-o05']),
    ('JI6', 'Chair', 'covid', 'inquiry_chair', 'ji-s06', ['ji-o06']),
    ('JI7', 'Member', 'covid', 'inquiry_member', 'ji-s06', ['ji-o07', 'ji-o08']),
]
LOCATORS = dict(zip((f'JI{i}' for i in range(1, 8)), [
    'Paragraph 1: Prime Minister (Chair) fragment',
    'Paragraph 1: state/territory first-minister fragment',
    'Schedule 1 clause 13(7): chair fragment',
    'Schedule 1 clause 8(1): ministerial class fragment',
    'First sentence of appointment paragraph: role fragment only',
    'Independent panel members table: Role column, first body row',
    'Independent panel members table: Role column, second and third body rows',
]))
CONTEXTS = {
    'national-cabinet': ('National Cabinet', 'intergovernmental_forum', ['ji-s01', 'ji-s02'],
                         ['AU', 'NSW', 'VIC', 'QLD', 'WA', 'SA', 'TAS', 'ACT', 'NT'], 'not_assessed'),
    'basin-council': ('Murray–Darling Basin Ministerial Council', 'intergovernmental_council', ['ji-s03', 'ji-s08'],
                      ['AU', 'NSW', 'VIC', 'QLD', 'SA', 'ACT'], 'not_assessed'),
    'robodebt': ('Royal Commission into the Robodebt Scheme', 'commonwealth_royal_commission', ['ji-s04', 'ji-s05'],
                 ['AU'], 'source_reports_concluded'),
    'covid': ('Commonwealth Government COVID-19 Response Inquiry', 'commonwealth_non_royal_inquiry', ['ji-s06', 'ji-s07'],
              ['AU'], 'historical_report_received'),
}
UNIVERSES = {
    'national-cabinet': ('ji-s01', 'office_or_membership_classes', 2),
    'basin-council': ('ji-s03', 'office_or_membership_classes', 2),
    'robodebt': ('ji-s04', 'publicly_enumerated_positions', 1),
    'covid': ('ji-s06', 'office_or_membership_classes', 3),
}
HTML_EDITION = 'Selected web-delivered HTML read 2026-10-12; no binary archive or known source edition date'
UNIVERSE_SELECTIONS = {
    'national-cabinet': (HTML_EDITION, "Only paragraph 1's two selected role/class fragments: Prime Minister (Chair) and State Premiers and the Territory Chief Ministers. Other mentions/roles and remaining text are controls or outside extraction, not a whole-page census."),
    'basin-council': ('Water Act 2007, compilation 34, volume 2, compilation date 2025-07-01, HTML read 2026-10-12', 'Only Chair of the Ministerial Council in Schedule 1 clause 13(7), and Minister of each of the Contracting Governments in clause 8(1). Headings, repeated legal terms, acting clauses, other bodies, functions and signatures are excluded.'),
    'robodebt': (HTML_EDITION, 'Only Royal Commissioner in the first sentence of the appointment paragraph. Second-sentence repetition, navigation, names and linked documents excluded.'),
    'covid': (HTML_EDITION, 'Role column of all three body rows under Independent panel members: Chair, Member, Member. Header, names, biographies, taskforce sentence and news cards excluded.'),
}
SOURCE_URLS = dict(zip((f'ji-s{i:02d}' for i in range(1, 9)), [
    'https://federation.gov.au/national-cabinet/terms-of-reference',
    'https://federation.gov.au/national-cabinet',
    'https://www.legislation.gov.au/C2007A00137/2025-07-01/2025-07-01/text/original/epub/OEBPS/document_2/document_2.html',
    'https://www.royalcommission.gov.au/robodebt',
    'https://robodebt.royalcommission.gov.au/publications/report',
    'https://www.pmc.gov.au/domestic-policy/commonwealth-government-covid-19-response-inquiry',
    'https://www.pmc.gov.au/resources/commonwealth-government-covid-19-response-inquiry-terms-reference',
    'https://www.directory.gov.au/portfolios/climate-change-energy-environment-and-water/murray-darling-basin-authority/murray-darling-basin-ministerial-council',
]))
DATES = {
    'ji-s02': [('forum_establishment_event', '2020-03-13', 'day')],
    'ji-s03': [('legislation_compilation_date', '2025-07-01', 'day')],
    'ji-s04': [('commission_establishment_event', '2022-08-18', 'day'), ('report_delivery_event', '2023-07-07', 'day'),
              ('updated_report_publication_event', '2023-07-11', 'day')],
    'ji-s05': [('report_presentation_event', '2023-07-07', 'day'), ('report_tabling_event', '2023-07-07', 'day'),
              ('report_publication_event', '2023-07-07', 'day'), ('updated_report_publication_event', '2023-07-11', 'day')],
    'ji-s06': [('report_received_event', '2024-10-25', 'day')],
    'ji-s07': [('original_report_deadline', '2024-09', 'month'), ('planned_inquiry_work_completion', '2024-09-30', 'day'),
              ('extended_report_delivery_deadline', '2024-10-25', 'day')],
    'ji-s08': [('directory_body_creation_claim', '1993-09-29', 'day'), ('source_updated', '2024-06-26', 'day')],
}
FAILED_ROUTES = [
    ('https://robodebt.royalcommission.gov.au/', 'timeout', 1, ['ji-s04', 'ji-s05']),
    ('https://www.mdba.gov.au/about-us/governance/ministerial-council', 'cache_miss', 1, ['ji-s03', 'ji-s08']),
    ('https://www.transparency.gov.au/publications/agriculture/murray-darling-basin-authority/murray-darling-basin-authority-annual-report-2024-25/part-3%3A-management-and-accountability/governance',
     'fetch_failed', 2, ['ji-s03', 'ji-s08']),
]
POOL_BOUNDARY = ('Only Member-labelled rows in the selected inquiry table, excluding its Chair-labelled row from this '
                 'analytical transcription pool. Not a legal exclusion of chair membership, current headcount, fixed establishment or capacity.')
POOL_LIMITS = ('Excluding the Chair-labelled row from this transcription pool does not assert that the chair lacks panel '
               'membership. No numbered seats or capacity.')
SOURCE_KEYS = set('id label url publisher purpose access_state method attempted_on read_on locator claim_summary date_observations source_publication_date source_updated_date source_binary_archived source_snapshot limits'.split())
PROPOSAL_KEYS = set('id title title_basis context_id role_type_id family_id jurisdiction_id source_id universe_id occurrence_ids locator recommendation decision_status applied proposed_position_id record_kind position_form position_form_basis pool_boundary function_facets duty_research_status rationale limits record_guards'.split())
CONTEXT_KEYS = set('id label kind context_kind status jurisdiction_id scope_kind participant_jurisdictions participant_scope_basis catalogue_admission_proposed proposed_body_id canonical_entity_id holder_retained identity_status legal_identity_status employment_status source_ids depends_on lifecycle_status lifecycle_limits'.split())
UNIVERSE_KEYS = set('id context_id source_ids jurisdiction_id scope_kind kind edition observed_on source_publication_date source_updated_date extraction_scope expected_occurrences counting_unit scope_complete_transcription institutional_completeness national_denominator'.split())
# Independently fixed historical roots, not learned from the supplied baseline.
# Later sibling releases remain possible without weakening earlier preservation.
PRIOR_ROOTS = (
    'coverage-checkpoint.2026-10-07', 'coverage-foundations.2026-10-07',
    'deferred-role-review.2026-10-07', 'diplomacy-review.2026-10-11',
    'identity-implementation.2026-10-07', 'identity-review.2026-10-07',
    'political-staff-review.2026-10-11', 'population-batch-02.2026-10-05',
    'population-batch-03.2026-10-05', 'population-batch-04.2026-10-05',
    'population-batch-05.2026-10-05', 'population-batch-06.2026-10-05',
    'population-batch-07.2026-10-05', 'population-batch-08.2026-10-05',
    'population-batch-09.2026-10-05', 'population-batch-10.2026-10-05',
    'population-batch-11.2026-10-07', 'population-batch-12.2026-10-07',
    'population-batch-13.2026-10-07', 'population-batch-14.2026-10-07',
    'population-batch-15.2026-10-07', 'population-batch-16.2026-10-07',
    'population-batch-17.2026-10-07', 'population-batch-18.2026-10-07',
    'population-batch-19.2026-10-08', 'population-batch-20.2026-10-09',
    'population-batch-21.2026-10-11', 'population-batch-22.2026-10-11',
    'review-application.2026-10-07', 'sa-nt-chart-review.2026-10-08',
    'sa-nt-chart-supplement.2026-10-09', 'spine.v0.1.0',
)
CANONICAL_PATHS = {
    'power-map/01-ontology/Canonical_glossary.md',
    'power-map/01-ontology/controlled-vocabulary.v0.2.0.json',
    'power-map/01-ontology/schemas/entity.schema.v0.2.0.json',
    'power-map/01-ontology/schemas/relationship.schema.v0.2.0.json',
    'power-map/01-ontology/releases/ontology-release.v0.3.0.json',
}


def prior_file_inventory(root=ROOT):
    root = Path(root)
    area = root / 'power-map/13-government-positions'
    return {str(p.relative_to(root)) for name in PRIOR_ROOTS for p in (area / name).rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}


def load_documents(package=HERE):
    return {name: json.loads((Path(package) / (name + '.json')).read_text()) for name in FILES}


def equal(a, b):
    """JSON types distinguish false from zero and true from one."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def validate(documents=None, check_files=True, package=HERE, root=ROOT):
    errors, counts = [], {}
    def check(condition, message):
        if not condition:
            errors.append(message)
    def index(rows, label):
        if not isinstance(rows, list):
            raise ValueError(label + ': list required')
        result = {}
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get('id'), str):
                raise ValueError(label + ': row/id malformed')
            check(row['id'] not in result, label + ': duplicate id')
            result[row['id']] = row
        return result
    def nonempty(obj, names, label):
        check(all(isinstance(obj.get(k), str) and obj[k].strip() for k in names), label + ': nonempty text')
    def hash_ref(ref, label):
        try:
            relative, digest = ref['path'], ref['sha256']
            if not isinstance(relative, str) or not isinstance(digest, str):
                raise ValueError('path/hash must be strings')
            check(bool(re.fullmatch('[0-9a-f]{64}', digest)), label + ': invalid sha256')
            path = (Path(root) / relative).resolve()
            if Path(relative).is_absolute() or not path.is_relative_to(Path(root).resolve()):
                raise ValueError('reference outside root or absolute')
            check(hashlib.sha256(path.read_bytes()).hexdigest() == digest, label + ': hash mismatch ' + relative)
            return path
        except (KeyError, TypeError, ValueError, OSError) as exc:
            errors.append(label + ': invalid reference: ' + str(exc))
            return None
    try:
        d = load_documents(package) if documents is None else documents
        s, src, r, u, g, b = (d[name] for name in FILES)
        check(hashlib.sha256(json.dumps(b, sort_keys=True, separators=(',', ':')).encode()).hexdigest() == BASELINE_CONTENT_SHA,
              'baseline: independently pinned preservation contract')
        check(s['status'] == 'research_authorized_decisions_pending' and r['status'] == 'pending_user_review', 'approval: pending research only')
        check(u['status'] == 'research_reconciliation_not_population' and g['status'] == 'open_research_gaps', 'scope: unapplied/open status')
        for obj in (s, r):
            check(obj['approval_actor'] is None and equal(obj['recommendation_actor'], ACTOR), 'actor: recommendation not human approval')
        for obj in (s, r, g):
            check(equal(obj['boundaries'], BOUNDARIES), 'boundaries: no application or expanded authority')
        for obj in (s, r, u, g, b):
            check(obj['recorded_on'] == OBSERVED, 'recorded date')
        check(s['retained_holds'] == r['retained_holds'] == g['retained_prior_holds'] == HOLDS, 'prior holds unchanged')
        check(s['family'] == 'joint_inquiry' and s['coverage_domain'] == 'boards', 'scope: existing taxonomy')
        check(s['maximum_contexts'] == 4 and s['maximum_candidates_per_context'] == 3, 'scope: bounded pilot')
        check(s['research_targets'] == [{'id': 'ji-context-' + key, 'label': x[0], 'kind': x[1]} for key, x in CONTEXTS.items()], 'scope: four distinct targets')
        check(src['observed_on'] == OBSERVED and src['holders_retained'] is False and src['attachments_inspected'] is False, 'sources: observation/privacy/no attachment reads')
        sources = index(src['observations'], 'sources')
        contexts = index(r['contexts'], 'contexts')
        proposals = index(r['proposals'], 'proposals')
        universes = index(u['universes'], 'universes')
        occurrences = index(u['occurrences'], 'occurrences')
        check(set(sources) == set(SOURCE_URLS), 'sources: exact eight HTML observations')
        check(set(contexts) == {'ji-context-' + key for key in CONTEXTS}, 'contexts: exact four')
        check(set(proposals) == {x[0] for x in EXPECTED}, 'proposals: exact seven decisions')
        check(set(universes) == {'ji-u-' + key for key in UNIVERSES}, 'universes: exact four')
        check(set(occurrences) == {f'ji-o{i:02d}' for i in range(1, 9)}, 'occurrences: exact eight')
        for ident, source in sources.items():
            check(set(source) == SOURCE_KEYS, ident + ': source closed fields')
            check(source['url'] == SOURCE_URLS.get(ident), ident + ': pinned URL')
            purpose = 'primary_title' if ident in {'ji-s01', 'ji-s03', 'ji-s04', 'ji-s06'} else 'lifecycle_control' if ident in {'ji-s05', 'ji-s07'} else 'context_control'
            check(source['purpose'] == purpose, ident + ': source purpose')
            check(source['access_state'] == 'html_read' and source['method'] == 'web_read' and source['source_binary_archived'] is False, ident + ': source access/snapshot')
            check(source['read_on'] == source['attempted_on'] == OBSERVED, ident + ': observation date')
            nonempty(source, ('publisher', 'locator', 'claim_summary', 'limits', 'source_snapshot'), ident)
            dates = source['date_observations']
            check([(x['kind'], x['value'], x['precision']) for x in dates] == DATES.get(ident, []), ident + ': exact typed dates')
            for dt in dates:
                check(set(dt) == {'kind', 'value', 'precision', 'subject', 'locator', 'role_validity_inferred'}, ident + ': date fields')
                check(dt['role_validity_inferred'] is False, ident + ': source event not office validity')
                nonempty(dt, ('subject', 'locator'), ident + ': date')
                if dt['precision'] == 'month':
                    check(bool(re.fullmatch(r'[0-9]{4}-[0-9]{2}', dt['value'])), ident + ': month precision')
                    date.fromisoformat(dt['value'] + '-01')
                else:
                    check(dt['precision'] == 'day', ident + ': day precision')
                    date.fromisoformat(dt['value'])
            check(source['source_publication_date'] is None, ident + ': no inferred page publication')
            check(source['source_updated_date'] == ('2024-06-26' if ident == 'ji-s08' else None), ident + ': source update')
        attempts = src['retrieval_attempts']
        check(len(attempts) == 3, 'retrieval: three route records')
        for attempt, expected in zip(attempts, FAILED_ROUTES):
            check((attempt['url'], attempt['outcome'], attempt.get('attempt_count', 1), attempt['alternative_source_ids']) == expected, 'retrieval: exact route/outcome/count')
            check(attempt['attempted_on'] == OBSERVED and attempt['method'] == 'web_open' and attempt['evidence_used'] is False, 'retrieval: failed route is not read evidence')
        check(sum(a.get('attempt_count', 1) for a in attempts) == 4, 'retrieval: four attempts')
        for short, (label, kind, source_ids, jurisdictions, lifecycle) in CONTEXTS.items():
            ident, joint = 'ji-context-' + short, short in {'national-cabinet', 'basin-council'}
            c = contexts[ident]
            check(set(c) == CONTEXT_KEYS, ident + ': context closed fields')
            check(c['label'] == label and c['kind'] == kind and c['context_kind'] == 'institutional_context', ident + ': exact context')
            check(c['jurisdiction_id'] == (None if joint else 'AU'), ident + ': joint is neither AU nor AUS')
            check(c['status'] == ('research_only_joint_model_pending' if joint else 'proposed_unapproved'), ident + ': context status')
            check(c['catalogue_admission_proposed'] is (not joint), ident + ': only Commonwealth contexts proposed')
            check(c['scope_kind'] == ('multi_government_arrangement' if joint else 'commonwealth_inquiry'), ident + ': context scope')
            check(c['participant_jurisdictions'] == jurisdictions and c['source_ids'] == source_ids, ident + ': source-scoped participants')
            check(c['depends_on'] == [x[0] for x in EXPECTED if x[2] == short], ident + ': decision dependencies')
            check(c['proposed_body_id'] is None and c['canonical_entity_id'] is None and c['holder_retained'] is False, ident + ': no IDs or holders')
            check(c['identity_status'] == 'provisional' and c['legal_identity_status'] == c['employment_status'] == 'not_assessed', ident + ': identity/legal guards')
            check(c['lifecycle_status'] == lifecycle, ident + ': lifecycle not role-validity')
            nonempty(c, ('lifecycle_limits', 'participant_scope_basis'), ident)
        check(contexts['ji-context-national-cabinet']['participant_scope_basis'].startswith('Analyst '), 'National Cabinet: participant mapping labeled analytical')
        check('not office abolition' in contexts['ji-context-robodebt']['lifecycle_limits'], 'Robodebt: conclusion is not office abolition')
        check('not legal dissolution or office validity' in contexts['ji-context-covid']['lifecycle_limits'], 'COVID: report schedule is not dissolution')
        for i, (ident, title, short, template, source, occurrence_ids) in enumerate(EXPECTED):
            p, joint = proposals[ident], i < 4
            check(set(p) == PROPOSAL_KEYS, ident + ': proposal closed fields')
            expected = dict(title=title, title_basis='exact_selected_source_fragment', context_id='ji-context-' + short,
                role_type_id=template, family_id='joint_inquiry', jurisdiction_id=None if joint else 'AU', source_id=source,
                universe_id='ji-u-' + short, occurrence_ids=occurrence_ids, locator=LOCATORS[ident],
                recommendation='defer_catalogue_admission' if joint else 'propose_description',
                decision_status='pending_user_review', applied=False, proposed_position_id=None,
                record_kind=None if joint else 'position_pool' if ident == 'JI7' else 'identifiable_position',
                position_form=None if joint else 'aggregate' if ident == 'JI7' else 'office',
                pool_boundary=POOL_BOUNDARY if ident == 'JI7' else None, function_facets=['unknown'],
                duty_research_status='not_assessed', record_guards=GUARDS)
            for key, value in expected.items():
                check(equal(p.get(key), value), ident + ': ' + key)
            nonempty(p, ('locator', 'position_form_basis', 'rationale', 'limits'), ident)
            if ident == 'JI7':
                check(p['limits'] == POOL_LIMITS, 'JI7: analytical exclusion is not legal chair exclusion')
        for i, ident in enumerate(f'ji-o{n:02d}' for n in range(1, 9)):
            row = occurrences[ident]
            pid = 'JI' + str(min(i + 1, 7))
            p = proposals[pid]
            fields = {'id', 'universe_id', 'source_id', 'context_id', 'title', 'locator', 'disposition', 'proposal_id', 'applied'}
            if i == 7:
                fields.add('duplicate_kind')
                check(row['duplicate_kind'] == 'repeated_member_class', 'repeat: one class not an extra seat')
            check(set(row) == fields, ident + ': occurrence closed fields')
            check([row[k] for k in ('title', 'universe_id', 'source_id', 'context_id')] == [p[k] for k in ('title', 'universe_id', 'source_id', 'context_id')], ident + ': exact selection links')
            check(row['proposal_id'] == pid and row['applied'] is False, ident + ': proposal unapplied')
            check(row['disposition'] == ('defer' if i < 4 else 'duplicate' if i == 7 else 'proposed_addition'), ident + ': disposition')
            nonempty(row, ('locator',), ident)
            if i < 6:
                check(row['locator'] == p['locator'], ident + ': exact occurrence locator')
        check(Counter(o['proposal_id'] for o in occurrences.values()) == dict(JI1=1, JI2=1, JI3=1, JI4=1, JI5=1, JI6=1, JI7=2), 'occurrence counts not seats')
        check(occurrences['ji-o07']['locator'].endswith('second body row') and occurrences['ji-o08']['locator'].endswith('third body row'), 'JI7: distinct observed rows same class')
        for short, (source, kind, n) in UNIVERSES.items():
            v, joint = universes['ji-u-' + short], short in {'national-cabinet', 'basin-council'}
            check(set(v) == UNIVERSE_KEYS, short + ': universe closed fields')
            check(v['context_id'] == 'ji-context-' + short and v['source_ids'] == [source], short + ': one source per universe')
            check(v['kind'] == kind and v['jurisdiction_id'] == (None if joint else 'AU'), short + ': exact universe kind/jurisdiction')
            check(v['scope_kind'] == ('multi_government_arrangement' if joint else 'commonwealth_inquiry'), short + ': universe scope')
            check(v['observed_on'] == OBSERVED and v['source_publication_date'] is None and v['source_updated_date'] is None, short + ': source dates')
            check(v['scope_complete_transcription'] is True and v['institutional_completeness'] == 'unknown' and v['national_denominator'] is False, short + ': bounded transcription only')
            check(v['expected_occurrences'] == n == sum(o['universe_id'] == v['id'] for o in occurrences.values()), short + ': selected occurrence count')
            check((v['edition'], v['extraction_scope']) == UNIVERSE_SELECTIONS[short], short + ': exact edition and narrow selected scope')
            nonempty(v, ('extraction_scope', 'edition', 'counting_unit'), short)
        check(equal(u['reconciliation'], dict(selected_occurrences=8, proposed_addition=3, defer=4, distinct_proposed_descriptions=3, national_denominator=False, duplicate=1)), 'reconciliation: exact non-additive totals')
        model = r['model_decision']
        check(set(model) == {'status', 'reason', 'schema_change_applied', 'jurisdiction_nodes_added', 'underlying_office_links', 'authority_edges', 'current_law_certified', 'review_requirements'}, 'model: closed fields')
        check(model['status'] == 'proposed_defer_joint_admissions' and model['schema_change_applied'] is False and model['current_law_certified'] is False, 'model: no schema/current-law decision')
        check(model['jurisdiction_nodes_added'] == model['underlying_office_links'] == model['authority_edges'] == [], 'model: no fabricated nodes or links')
        check(len(model['review_requirements']) == 4 and all(isinstance(x, str) and x for x in model['review_requirements']), 'model: future review requirements')
        conditional = r['conditional_application']
        expected_counts = dict(additional_descriptions=3, additional_identifiable=2, additional_pools=1, additional_contexts=2,
            total_descriptions=675, total_identifiable=617, total_pools=58, total_contexts=279, used_templates=107,
            total_templates=217, represented_families=19, coverage_cell_status_changes=0)
        check(set(conditional) == set(expected_counts) | {'condition', 'limits'}, 'conditional: closed fields')
        for key, value in expected_counts.items():
            check(equal(conditional[key], value), 'conditional: ' + key)
        nonempty(conditional, ('condition', 'limits'), 'conditional')
        gaps = index(g['gaps'], 'gaps')
        check(set(gaps) == {f'JI-G{i}' for i in range(1, 8)}, 'gaps: seven retained gaps')
        statuses = ['model_review_required', 'unresolved', 'not_assessed', 'not_assessed', 'outside_selected_scope', 'not_surveyed', 'not_assessed']
        for i, gap in enumerate(gaps.values()):
            check(gap['status'] == statuses[i] and gap['closure_claimed'] is False, 'gap: unresolved status')
            check(set(gap['source_ids']) <= sources.keys() and set(gap['decision_ids']) <= proposals.keys(), 'gap: valid references')
            nonempty(gap, ('topic', 'next_evidence'), 'gap')
        base = r['base_catalogue']
        check(base == dict(path=BASE_PATH, sha256=BASE_SHA, descriptions=672, contexts=277), 'base: exact frozen catalogue')
        for key, n in [('prior_package_files', 475), ('receipts', 32), ('canonical_files', 5)]:
            refs = b[key]
            check(len(refs) == n == len({x['path'] for x in refs}), 'baseline: exact unique ' + key)
            check(all(set(x) == {'path', 'sha256'} and isinstance(x['path'], str) and isinstance(x['sha256'], str) and re.fullmatch('[0-9a-f]{64}', x['sha256']) for x in refs), 'baseline: reference fields/hash')
        check({x['path'] for x in b['canonical_files']} == CANONICAL_PATHS, 'baseline: exact canonical paths')
        check(b['recorded_receipt_references_checked'] == 443 and b['prior_receipt_errors'] == [], 'baseline: prior receipt counts')
        check(b['navigation_before']['path'] == 'power-map/13-government-positions/README.md', 'baseline: navigation path')
        if check_files:
            inventory = prior_file_inventory(root)
            check({x['path'] for x in b['prior_package_files']} == inventory, 'baseline: prior file inventory mismatch')
            check({x['path'] for x in b['receipts']} == {p for p in inventory if Path(p).name == 'verification.json'}, 'baseline: prior receipt inventory mismatch')
            for key in ('prior_package_files', 'canonical_files', 'receipts'):
                for ref in b[key]:
                    hash_ref(ref, key)
                counts[key] = len(b[key])
            checked = 0
            for ref in b['receipts']:
                path = hash_ref(ref, 'receipt')
                if path is not None:
                    for item in json.loads(path.read_text())['files']:
                        if item['path'] != b['navigation_before']['path']:
                            hash_ref(item, 'receipt artifact')
                            checked += 1
            counts['receipt_file_references'] = checked
            check(checked == 443, 'baseline: actual receipt reference count')
            path = (Path(package) / base['path']).resolve()
            check(path.is_relative_to(Path(root).resolve()), 'base: within root')
            check(hashlib.sha256(path.read_bytes()).hexdigest() == BASE_SHA, 'base: catalogue unchanged')
            catalogue = json.loads(path.read_text())
            check((len(catalogue['positions']), len(catalogue['bodies']), len(catalogue['sources'])) == (672, 277, 682), 'base: unchanged dimensions')
            check(hashlib.sha256((Path(root) / SCHEMA_PATH).read_bytes()).hexdigest() == SCHEMA_SHA, 'base: local schema unchanged')
            family = next(f for f in catalogue['families'] if f['id'] == 'joint_inquiry')
            check(family['domain'] == 'boards', 'base: family domain is mechanical indexing')
            templates = {t['id'] for t in catalogue['role_types'] if t['family_id'] == 'joint_inquiry'}
            check(all(p['role_type_id'] in templates for p in proposals.values()), 'base: existing templates only')
            check(not any(set(p['role_type_ids']) & templates for p in catalogue['positions']), 'base: family not yet populated')
            used = {t for p in catalogue['positions'] for t in p['role_type_ids']}
            proposed = {p['role_type_id'] for p in proposals.values() if p['recommendation'] == 'propose_description'}
            check(len(used | proposed) == 107, 'conditional: only three admitted-template candidates')
            check(next(c for c in catalogue['coverage'] if (c['jurisdiction_id'], c['domain']) == ('AU', 'boards'))['status'] == 'sampled', 'conditional: no new coverage status')
    except (KeyError, TypeError, ValueError, OSError, AttributeError, IndexError, StopIteration, OverflowError) as exc:
        errors.append('malformed or missing package data: ' + str(exc))
    return dict(ok=not errors, errors=errors, checks=counts)


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(not result['ok'])
