"""Read-only gate: approve four joint-admission holds and three inquiry descriptions.

Approval of JI1-JI7 is not admission of seven roles, joint jurisdiction creation,
an inquiry seat count, a statutory-powers decision or certification of currentness.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = HERE.parent
PARENT = AREA / 'population-batch-22.2026-10-11'
RESEARCH = AREA / 'joint-inquiry-review.2026-10-12'
SCHEMA_PATH = AREA / 'population-batch-16.2026-10-07/schema.json'
CORE = AREA / 'spine.v0.1.0'
DATE = '2026-10-12'
PARENT_SHA = 'ce9c8f5104c61eb3424d9281b9ddfc734fc20df6445ff529ee3650f8431790e7'
SCHEMA_SHA = '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'
RESEARCH_HASHES = {
    'recommendations.json': 'ba07c3d1da1edfdad83e7b43ee0fce045b9df8274a2989b033aed47fdf464263',
    'sources.json': '29cc7ce0d2cadd7d33c830640dfad75d3d90a6e92ccd1385aa509d23bd9be55c',
    'source-universes.json': 'a4f19b7c9a3e12f3dc280406725d97239446c893f0f155f5441fe4950172379a',
    'scope.json': 'a59bcb2867709d77ec5282a6e1c12d86478beb6e6117661e36475483df8df396',
    'gaps.json': 'c5c0f17e7027aacc3fa852ecc9d6d6168d0f88037c704f1fc8d6ea77f679bca2',
    'preservation-baseline.json': 'd89852a99cb1036f21022f1fa0e9c139f01421b0c26f8ce7c8db61dc225be8fa',
    'verification.json': '72cad7e6c576c277469d70e20447a56206e1fccc3f5e35106d58cb28b9ef55d0',
}
INPUT_FILES = ('approval.json', 'preservation-baseline.json', 'additions.json',
               'source-adapters.json', 'application-ledger.json')
# Seal only after independent semantic review of the completed application.
INPUT_HASHES = {
    'approval.json': 'ae40cd5f5d021c2bb508c2c571f87504b965442c70ff3392280169a86fa034b2',
    'preservation-baseline.json': 'c4487288fb5421c14f55cd336c44739ec5353c461ca4776e7ae1d1874ac6b92f',
    'additions.json': '47d49fed01470d953da35d9f19ee255a20610ca5a26abe1acdff67eb0b88bbe2',
    'source-adapters.json': 'd91090e132f2efa431626b3de7a0c68bfba16286957473c5fbed46a52dbf367f',
    'application-ledger.json': '3fe780c96e071d04aa316761a1ed7683fbc4de79fce798853e8b44591f87fa93',
}
ACTOR = dict(kind='assistant', role='P', human_review_claimed=False)
DECISIONS = [f'JI{i}' for i in range(1, 8)]
ADMITTED = DECISIONS[4:]
JOINT_HOLDS = DECISIONS[:4]
PRIOR_HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652']
HOLDS = PRIOR_HOLDS + JOINT_HOLDS
POSITION_IDS = ['gpo-0673', 'gpo-0674', 'gpo-0675']
BODY_IDS = ['gpb-0278', 'gpb-0279']
POSITION_BY_DECISION = dict(zip(ADMITTED, POSITION_IDS))
BODY_BY_DECISION = dict(zip(ADMITTED, [BODY_IDS[0], BODY_IDS[1], BODY_IDS[1]]))
BODY_BY_CONTEXT = dict(zip(['ji-context-robodebt', 'ji-context-covid'], BODY_IDS))
SOURCE_IDS = ['b23-ji-s04', 'b23-ji-s05', 'b23-ji-s06', 'b23-ji-s07']
PRIMARY_SOURCE_IDS = ['b23-ji-s04', 'b23-ji-s06']
MAPPINGS = ['royal_commissioner', 'inquiry_chair', 'inquiry_member']
BOUNDARIES = dict(new_descriptions=3, new_role_templates=0, new_institutional_contexts=2,
    new_source_observations=4, holders_included=False, aliases_approved=[], identity_cases_decided=0,
    authority_edges_added=0, jurisdiction_nodes_added=0, schema_changed=False, canonical_import=False,
    database_writes=False, outreach='prohibited', mcp_deployment=False, new_source_reads_claimed=0,
    new_retrievals_claimed=0, prior_packages_unchanged=True)
INPUT_ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration, AttributeError)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def require(errors, condition, message):
    if not condition:
        errors.append(message)


def supplied(value, filename):
    return read(HERE / filename) if value is None else value


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def safe(value, base=ROOT):
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise ValueError('nonempty relative reference required')
    path = (base / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('out-of-repository reference')
    return path


def pointer(document, value):
    if value == '':
        return document
    if not isinstance(value, str) or not value.startswith('/'):
        raise ValueError('JSON pointer required')
    for token in value[1:].split('/'):
        if '~' in token.replace('~0', '').replace('~1', ''):
            raise ValueError('invalid JSON pointer escape')
        token = token.replace('~1', '/').replace('~0', '~')
        if isinstance(document, list):
            if not token.isdecimal() or (len(token) > 1 and token[0] == '0'):
                raise ValueError('invalid JSON array index')
            document = document[int(token)]
        elif isinstance(document, dict):
            document = document[token]
        else:
            raise ValueError('pointer traverses scalar')
    return document


def frozen_ref(filename, where=None):
    result = {'file': '../' + RESEARCH.name + '/' + filename, 'sha256': RESEARCH_HASHES[filename]}
    if where is not None:
        result['pointer'] = where
    return result


def research():
    return {name: read(RESEARCH / name) for name in RESEARCH_HASHES}


def validate_refs(value, label='reference'):
    errors = []
    def walk(obj, where):
        if isinstance(obj, list):
            for i, child in enumerate(obj):
                walk(child, where + '/' + str(i))
        elif isinstance(obj, dict):
            if 'file' in obj or 'pointer' in obj:
                try:
                    require(errors, set(obj) in ({'file', 'sha256'}, {'file', 'sha256', 'pointer'}), where + ':closed-fields')
                    path = safe(obj['file'], HERE)
                    require(errors, sha(path) == obj['sha256'], where + ':hash')
                    if 'pointer' in obj:
                        pointer(read(path), obj['pointer'])
                except INPUT_ERRORS as exc:
                    errors.append(where + ':invalid:' + type(exc).__name__)
            for key, child in obj.items():
                walk(child, where + '/' + str(key))
    walk(value, label)
    return errors


def input_seals(inputs):
    errors = []
    require(errors, set(INPUT_HASHES) == set(INPUT_FILES), 'inputs:complete-seals-required')
    for filename in INPUT_FILES:
        require(errors, sha(HERE / filename) == INPUT_HASHES.get(filename), 'input:file-seal:' + filename)
        require(errors, exact(inputs[filename], read(HERE / filename)), 'input:supplied-object-seal:' + filename)
    return errors


def preservation(baseline=None, check_files=True):
    errors, counts = [], {}
    try:
        baseline = supplied(baseline, 'preservation-baseline.json')
        previous = read(RESEARCH / 'preservation-baseline.json')
        receipt = read(RESEARCH / 'verification.json')
        expected_files = previous['prior_package_files'] + [
            {'path': x['path'], 'sha256': x['sha256']} for x in receipt['files']]
        current_receipt = {'path': str((RESEARCH / 'verification.json').relative_to(ROOT)),
                           'sha256': RESEARCH_HASHES['verification.json']}
        expected_files.append(current_receipt)
        for key, expected in [('prior_package_files', expected_files),
                              ('receipts', previous['receipts'] + [current_receipt]),
                              ('canonical_files', previous['canonical_files'])]:
            actual = baseline[key]
            require(errors, exact(sorted(actual, key=lambda x: x['path']), sorted(expected, key=lambda x: x['path'])),
                    'preservation:closed-universe:' + key)
            require(errors, len(actual) == len({x['path'] for x in actual}), 'preservation:unique:' + key)
            counts[key] = len(actual)
            if check_files:
                for ref in actual:
                    require(errors, set(ref) == {'path', 'sha256'}, 'preservation:reference-fields')
                    require(errors, sha(safe(ref['path'])) == ref['sha256'], 'preservation:hash:' + ref['path'])
        require(errors, baseline['recorded_on'] == DATE, 'preservation:date')
        require(errors, baseline['prior_receipt_errors'] == [], 'preservation:prior-errors')
        require(errors, baseline['recorded_receipt_references_checked'] == 452, 'preservation:receipt-reference-count')
        require(errors, counts == {'prior_package_files': 485, 'receipts': 33, 'canonical_files': 5}, 'preservation:counts')
        require(errors, exact(baseline['navigation_before'], receipt['navigation_after']), 'preservation:navigation-start')
        if check_files:
            # The frozen research gate inventories its 32 prior roots; also
            # close this newly inherited research root, not future siblings.
            research_files = {str(p.relative_to(ROOT)) for p in RESEARCH.rglob('*')
                if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
            require(errors, research_files == {x['path'] for x in receipt['files']} | {current_receipt['path']},
                    'preservation:research-file-inventory')
            require(errors, sha(PARENT / 'catalog.json') == PARENT_SHA, 'preservation:parent-catalogue')
            checked = 0
            for ref in baseline['receipts']:
                for item in read(safe(ref['path']))['files']:
                    if item['path'] != baseline['navigation_before']['path']:
                        require(errors, sha(safe(item['path'])) == item['sha256'], 'preservation:nested-reference:' + item['path'])
                        checked += 1
            require(errors, checked == 452, 'preservation:actual-nested-count')
    except INPUT_ERRORS as exc:
        errors.append('preservation:input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


def validate_application(approval, ledger, additions, documents=None):
    errors = []
    try:
        documents = research() if documents is None else documents
        proposals = documents['recommendations.json']['proposals']
        contexts = documents['recommendations.json']['contexts']
        sources = documents['sources.json']['observations']
        universes = documents['source-universes.json']
        require(errors, set(approval) == {'schema_version', 'recorded_on', 'approval_actor', 'recommendation_actor',
            'user_instruction', 'approved_recommendations', 'approved_decisions', 'approved_hold_decisions',
            'admission_decisions', 'scope', 'retained_prior_holds', 'joint_admission_holds', 'continuing_holds', 'boundaries'}, 'approval:closed-fields')
        require(errors, set(ledger) == {'recorded_on', 'recommendation_actor', 'approval_actor', 'approval_ref',
            'decisions', 'occurrence_applications', 'source_universe_applications', 'model_safeguards', 'counts',
            'retained_prior_holds', 'joint_admission_holds', 'continuing_holds', 'boundaries', 'limits'}, 'ledger:closed-fields')
        require(errors, approval['schema_version'] == '0.1.0', 'approval:schema-version')
        for obj, label in [(approval, 'approval'), (ledger, 'ledger')]:
            require(errors, obj['recorded_on'] == DATE, label + ':date')
            require(errors, exact(obj['recommendation_actor'], ACTOR), label + ':recommendation-actor')
            require(errors, obj['approval_actor'] == 'user', label + ':approval-actor')
            require(errors, obj['retained_prior_holds'] == PRIOR_HOLDS, label + ':prior-holds')
            require(errors, obj['joint_admission_holds'] == JOINT_HOLDS, label + ':joint-holds')
            require(errors, obj['continuing_holds'] == HOLDS, label + ':continuing-holds')
            require(errors, exact(obj['boundaries'], BOUNDARIES), label + ':boundaries')
        require(errors, approval['user_instruction'] == 'JI1–JI7 approved', 'approval:literal-instruction')
        require(errors, approval['approved_decisions'] == DECISIONS and approval['approved_hold_decisions'] == JOINT_HOLDS
                and approval['admission_decisions'] == ADMITTED, 'approval:four-holds-three-admissions')
        require(errors, approval['approved_recommendations'] == frozen_ref('recommendations.json'), 'approval:recommendation-ref')
        require(errors, ledger['approval_ref'] == 'approval.json', 'ledger:approval-ref')
        require(errors, [d['decision_id'] for d in ledger['decisions']] == DECISIONS, 'ledger:seven-decisions')
        for i, (row, proposal) in enumerate(zip(ledger['decisions'], proposals)):
            ident, admitted = proposal['id'], proposal['id'] in ADMITTED
            ci, context = next((j, c) for j, c in enumerate(contexts) if c['id'] == proposal['context_id'])
            si, source = next((j, s) for j, s in enumerate(sources) if s['id'] == proposal['source_id'])
            expected = dict(decision_id=ident, decision='admit_source_description' if admitted else 'retain_admission_hold',
                decision_applied=True, approved_by='user', approved_on=DATE, new_position_id=POSITION_BY_DECISION.get(ident),
                catalogue_record_created=admitted, body_id=BODY_BY_DECISION.get(ident), title=proposal['title'],
                role_type_id=proposal['role_type_id'], record_kind=proposal['record_kind'], position_form=proposal['position_form'],
                position_form_basis=proposal['position_form_basis'], pool_boundary=proposal['pool_boundary'],
                function_facets=['unknown'], recommendation_ref=frozen_ref('recommendations.json', '/proposals/' + str(i)),
                context_ref=frozen_ref('recommendations.json', '/contexts/' + str(ci)),
                accepted_scope='historical_public_source_description_and_bounded_analytical_mapping_only' if admitted else
                    'approved_continuing_admission_hold_no_catalogue_record_or_schema_migration',
                justification=proposal['rationale'], occurrence_ids=proposal['occurrence_ids'], record_guards=proposal['record_guards'],
                evidence=[dict(source_id=source['id'], catalogue_source_id='b23-' + source['id'] if admitted else None,
                    role='primary_description_evidence' if admitted else 'held_role_class_reference_only',
                    origin_ref=frozen_ref('sources.json', '/observations/' + str(si)), locator=proposal['locator'])],
                context_evidence=[dict(research_source_id=s['id'], catalogue_source_id='b23-' + s['id'] if admitted else None,
                    origin_ref=frozen_ref('sources.json', '/observations/' + str(j)),
                    claim_scope='context_and_temporal_controls_not_additional_positions')
                    for j, s in enumerate(sources) if s['id'] in context['source_ids']],
                date_observations=[dict(source_id=s['id'], **dt) for s in sources if s['id'] in context['source_ids']
                                   for dt in s['date_observations']])
            require(errors, set(row) == set(expected) | {'remaining_limits'}, 'ledger:' + ident + ':closed-fields')
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'ledger:' + ident + ':' + key)
            require(errors, proposal['limits'] in row['remaining_limits'] and context['lifecycle_limits'] in row['remaining_limits'],
                    'ledger:' + ident + ':remaining-limits')
        expected_occurrences = []
        for i, o in enumerate(universes['occurrences']):
            hold, repeated = o['proposal_id'] in JOINT_HOLDS, o['disposition'] == 'duplicate'
            expected_occurrences.append(dict(occurrence_id=o['id'], decision_id=o['proposal_id'], universe_id=o['universe_id'],
                source_id=o['source_id'], title=o['title'], locator=o['locator'],
                origin_ref=frozen_ref('source-universes.json', '/occurrences/' + str(i)), research_disposition=o['disposition'],
                application_disposition='held_not_admitted' if hold else 'reconciled_repeated_member_class' if repeated else 'admitted_description',
                resolved_position_id=POSITION_BY_DECISION.get(o['proposal_id']), catalogue_record_created=not (hold or repeated),
                counting_limit='Occurrence is a selected source label/class, not a person, fixed seat or pool capacity.'))
        require(errors, exact(ledger['occurrence_applications'], expected_occurrences), 'ledger:exact-eight-occurrence-outcomes')
        require(errors, len(ledger['source_universe_applications']) == 4, 'ledger:four-universe-applications')
        for i, (row, universe) in enumerate(zip(ledger['source_universe_applications'], universes['universes'])):
            related = [o for o in expected_occurrences if o['universe_id'] == universe['id']]
            expected = dict(universe_id=universe['id'], origin_ref=frozen_ref('source-universes.json', '/universes/' + str(i)),
                catalogue_source_ids=[] if i < 2 else ['b23-' + sid for sid in universe['source_ids']],
                selected_occurrences=universe['expected_occurrences'],
                admitted_descriptions=sum(o['catalogue_record_created'] for o in related),
                held_occurrences=sum(o['application_disposition'] == 'held_not_admitted' for o in related),
                repeated_class_occurrences=sum(o['application_disposition'] == 'reconciled_repeated_member_class' for o in related))
            for key in ('source_ids', 'jurisdiction_id', 'scope_kind', 'kind', 'edition', 'observed_on',
                        'extraction_scope', 'counting_unit', 'institutional_completeness', 'national_denominator'):
                expected[key] = universe[key]
            require(errors, exact(row, expected), 'ledger:exact-universe:' + universe['id'])
        safeguards = dict(joint_model_status='admission_holds_approved_model_review_still_required',
            schema_migration_approved=False, jurisdiction_nodes_added=[], underlying_office_links_created=[],
            authority_edges_created=[], joint_contexts_admitted=[], joint_source_observations_projected=[],
            current_law_certified=False, record_form_is_analytical=True, member_pool_is_not_fixed_seats=True,
            chair_row_exclusion_is_not_legal_nonmembership=True)
        require(errors, exact(ledger['model_safeguards'], safeguards), 'ledger:model-safeguards')
        require(errors, exact(ledger['counts'], dict(approved_decisions=7, approved_admission_holds=4,
            new_descriptions=3, new_identifiable_descriptions=2, new_pools=1, new_contexts=2, new_sources=4,
            primary_position_sources=2, lifecycle_context_controls=2, selected_occurrences=8,
            admitted_occurrences=3, held_occurrences=4, repeated_member_class_occurrences=1)), 'ledger:exact-counts')
        require(errors, [p['id'] for p in additions['positions']] == POSITION_IDS, 'application:only-three-new-positions')
        require(errors, [c['id'] for c in additions['bodies']] == BODY_IDS, 'application:only-two-new-contexts')
        errors.extend(validate_refs(approval, 'approval-ref'))
        errors.extend(validate_refs(ledger, 'ledger-ref'))
    except INPUT_ERRORS as exc:
        errors.append('application:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_adapters(adapters, documents=None):
    errors = []
    try:
        documents = research() if documents is None else documents
        sources = documents['sources.json']['observations']
        proposals = documents['recommendations.json']['proposals']
        contexts = documents['recommendations.json']['contexts']
        require(errors, set(adapters) == {'recorded_on', 'new_source_reads_claimed', 'new_retrievals_claimed',
            'new_attachment_inspections_claimed', 'adapters', 'context_projections', 'controls_not_projected',
            'failed_retrievals_ref', 'failed_retrievals_projected_as_sources', 'limits'}, 'adapters:closed-fields')
        for key in ('new_source_reads_claimed', 'new_retrievals_claimed', 'new_attachment_inspections_claimed'):
            require(errors, exact(adapters[key], 0), 'adapters:' + key)
        require(errors, adapters['recorded_on'] == DATE, 'adapters:date')
        require(errors, [r['catalogue_source_id'] for r in adapters['adapters']] == SOURCE_IDS, 'adapters:four-unique-inquiry-sources')
        selected = [(i, s) for i, s in enumerate(sources) if 'b23-' + s['id'] in SOURCE_IDS]
        for row, (index, source) in zip(adapters['adapters'], selected):
            primary = 'b23-' + source['id'] in PRIMARY_SOURCE_IDS
            related = [(i, p) for i, p in enumerate(proposals) if p['id'] in ADMITTED and p['source_id'] == source['id']]
            expected = dict(catalogue_source_id='b23-' + source['id'], research_source_id=source['id'],
                origin_ref=frozen_ref('sources.json', '/observations/' + str(index)),
                original_access_state='html_read', original_read_on=DATE, original_attempted_on=DATE,
                title_label_kind='research_label_not_verbatim_page_title', date_observations=source['date_observations'],
                source_publication_date=source['source_publication_date'], source_updated_date=source['source_updated_date'],
                source_binary_archived=False, new_read_claimed=False, new_retrieval_claimed=False,
                new_attachment_inspection_claimed=False, dates_establish_position_validity=False,
                primary_claim_scope='existence_and_label_only' if primary else 'context_or_lifecycle_only_not_position_existence',
                position_existence_evidence=primary, decision_ids=[p['id'] for _, p in related],
                position_ids=[POSITION_BY_DECISION[p['id']] for _, p in related],
                body_ids=[BODY_BY_CONTEXT[c['id']] for c in contexts if c['id'] in BODY_BY_CONTEXT and source['id'] in c['source_ids']],
                recommendation_refs=[frozen_ref('recommendations.json', '/proposals/' + str(i)) for i, _ in related])
            require(errors, exact(row, expected), 'adapters:exact-source:' + source['id'])
        require(errors, len(adapters['context_projections']) == 2, 'adapters:two-inquiry-contexts')
        for row, (i, context) in zip(adapters['context_projections'], [(i, c) for i, c in enumerate(contexts) if c['id'] in BODY_BY_CONTEXT]):
            expected = dict(body_id=BODY_BY_CONTEXT[context['id']], research_context_id=context['id'],
                origin_ref=frozen_ref('recommendations.json', '/contexts/' + str(i)),
                context_kind=context['kind'], jurisdiction_id='AU', research_source_ids=context['source_ids'],
                catalogue_source_ids=['b23-' + sid for sid in context['source_ids']],
                holder_retained=False, dates_establish_position_validity=False, enduring_identity_established=False,
                complete_establishment_claimed=False, authority_edges_created=False,
                date_observations=[dict(research_source_id=s['id'], catalogue_source_id='b23-' + s['id'],
                                       observations=s['date_observations']) for s in sources if s['id'] in context['source_ids']])
            for key in ('scope_kind', 'participant_jurisdictions', 'participant_scope_basis', 'depends_on',
                        'identity_status', 'legal_identity_status', 'employment_status', 'lifecycle_status', 'lifecycle_limits'):
                expected[key] = context[key]
            require(errors, exact(row, expected), 'adapters:exact-context:' + context['id'])
        expected_controls = [dict(research_source_id=s['id'], origin_ref=frozen_ref('sources.json', '/observations/' + str(i)),
            claim_summary=s['claim_summary'], limits=s['limits'],
            reason='Joint-arrangement research remains reference-only under approved JI1-JI4 holds; not a catalogue source, context, position, jurisdiction or authority-edge admission.')
            for i, s in enumerate(sources) if 'b23-' + s['id'] not in SOURCE_IDS]
        require(errors, exact(adapters['controls_not_projected'], expected_controls), 'adapters:four-joint-observations-not-projected')
        require(errors, adapters['failed_retrievals_ref'] == frozen_ref('sources.json', '/retrieval_attempts'), 'adapters:failed-route-reference')
        require(errors, adapters['failed_retrievals_projected_as_sources'] is False, 'adapters:failed-routes-not-evidence')
        errors.extend(validate_refs(adapters, 'adapter-ref'))
    except INPUT_ERRORS as exc:
        errors.append('adapters:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_catalog(data=None, additions=None, approval=None, adapters=None, ledger=None,
                     baseline=None, check_parent=True, check_files=True):
    errors = []
    try:
        catalog = supplied(data, 'catalog.json')
        additions = supplied(additions, 'additions.json')
        approval = supplied(approval, 'approval.json')
        adapters = supplied(adapters, 'source-adapters.json')
        ledger = supplied(ledger, 'application-ledger.json')
        baseline = supplied(baseline, 'preservation-baseline.json')
        inputs = dict(zip(INPUT_FILES, (approval, baseline, additions, adapters, ledger)))
        parent, documents = read(PARENT / 'catalog.json'), research()
        require(errors, sha(PARENT / 'catalog.json') == PARENT_SHA, 'parent:catalogue-seal')
        require(errors, sha(SCHEMA_PATH) == SCHEMA_SHA, 'schema:file-seal')
        for filename, digest in RESEARCH_HASHES.items():
            require(errors, sha(RESEARCH / filename) == digest, 'research:file-seal:' + filename)
        if check_files:
            errors.extend(input_seals(inputs))
        schema = read(SCHEMA_PATH)
        Draft202012Validator.check_schema(schema)
        errors.extend('schema:' + e.json_path + ':' + str(e.validator) + ':' + e.message[:250]
                      for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(catalog))
        require(errors, set(catalog) == set(parent), 'inheritance:top-level-fields')
        for key in parent.keys() - {'positions', 'bodies', 'sources', 'coverage', 'created_on'}:
            require(errors, exact(catalog[key], parent[key]), 'inheritance:' + key)
        require(errors, catalog['created_on'] == DATE, 'catalogue:snapshot-date')
        require(errors, set(additions) == {'positions', 'role_types', 'bodies', 'sources'}, 'additions:closed-fields')
        require(errors, additions['role_types'] == [], 'additions:no-template-changes')
        for key, start, total in [('positions', 672, 675), ('bodies', 277, 279), ('sources', 682, 686)]:
            require(errors, exact(catalog[key][:start], parent[key]), 'inheritance:' + key)
            require(errors, exact(catalog[key][start:], additions[key]), 'additions:' + key)
            require(errors, len(catalog[key]) == total, 'catalogue:count:' + key)
        proposals = documents['recommendations.json']['proposals'][4:]
        sources = {s['id']: s for s in documents['sources.json']['observations']}
        contexts = documents['recommendations.json']['contexts'][2:]
        require(errors, [p['id'] for p in additions['positions']] == POSITION_IDS, 'positions:closed-three')
        require(errors, [b['id'] for b in additions['bodies']] == BODY_IDS, 'bodies:closed-two')
        require(errors, [s['id'] for s in additions['sources']] == SOURCE_IDS, 'sources:closed-four')
        for i, (row, proposal) in enumerate(zip(additions['positions'], proposals)):
            expected = dict(id=POSITION_IDS[i], title=proposal['title'], body_id=BODY_BY_DECISION[proposal['id']],
                jurisdiction_id='AU', government_level='commonwealth', record_kind=proposal['record_kind'],
                position_form=proposal['position_form'], role_type_ids=[MAPPINGS[i]], function_facets=['unknown'],
                classification_status='analyst_proposed', identity_status='provisional', canonical_entity_id=None,
                existence_basis='public_source_description', current_status='not_assessed', vacancy_status='not_assessed',
                observed_on=DATE, valid_from=None, valid_to=None, capacity=None, pool_boundary=proposal['pool_boundary'],
                review_status='unreviewed')
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'position:' + proposal['id'] + ':' + key)
            require(errors, exact(row['evidence'], [dict(source_id='b23-' + proposal['source_id'],
                locator=proposal['locator'], claim_scope='existence_and_label_only')]), 'position:' + proposal['id'] + ':primary-evidence')
            require(errors, proposal['limits'] in row['limitations'], 'position:' + proposal['id'] + ':source-limits')
            if proposal['id'] == 'JI7':
                require(errors, proposal['pool_boundary'] in row['limitations'], 'position:JI7:pool-boundary-retained')
        for row, context in zip(additions['bodies'], contexts):
            expected = dict(id=BODY_BY_CONTEXT[context['id']], label=context['label'], jurisdiction_id='AU',
                context_kind='institutional_context', canonical_entity_id=None,
                source_ids=['b23-' + s for s in context['source_ids']], identity_status='provisional')
            require(errors, exact(row, expected), 'body:' + context['id'] + ':exact-context')
        for row in additions['sources']:
            original = sources[row['id'].removeprefix('b23-')]
            for key, value in dict(id='b23-' + original['id'], url=original['url'], title=original['label'],
                publisher=original['publisher'], accessed_on=DATE, access_state='html_read',
                locator=original['locator'], scope=original['claim_summary']).items():
                require(errors, exact(row.get(key), value), 'source:' + original['id'] + ':' + key)
            require(errors, original['limits'] in row['limits'], 'source:' + original['id'] + ':source-limits')
        expected_coverage = copy.deepcopy(parent['coverage'])
        cell = next(c for c in expected_coverage if (c['jurisdiction_id'], c['domain']) == ('AU', 'boards'))
        cell['record_ids'].extend(POSITION_IDS)
        cell['source_ids'].extend(PRIMARY_SOURCE_IDS)
        require(errors, exact(catalog['coverage'], expected_coverage), 'coverage:exact-membership-only-change')
        errors.extend(validate_application(approval, ledger, additions, documents))
        errors.extend(validate_adapters(adapters, documents))
        assembler = module('b23_assembler', HERE / 'assemble_batch.py')
        generated = assembler.prepare()
        require(errors, exact(additions, generated['additions']), 'reproduction:additions')
        require(errors, exact(adapters, generated['source-adapters']), 'reproduction:adapters')
        require(errors, exact(catalog, assembler.build()), 'reproduction:catalogue')
        if not errors:
            projected = copy.deepcopy(catalog)
            projected['schema_version'] = '0.1.0'
            for source in projected['sources']:
                if source['access_state'] == 'pdf_read':
                    source['access_state'] = 'html_read'
            errors.extend(module('b23_core', CORE / 'validate.py').validate_catalog(projected, read(CORE / 'schema.json')))
        if check_parent:
            for label, result in parent_gates().items():
                if result.get('ok') is not True:
                    errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
    except INPUT_ERRORS as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def parent_gates():
    return {'parent_batch22': module('b23_parent_gate', PARENT / 'validate_batch.py').validate_release(),
            'frozen_joint_inquiry_review': module('b23_research_gate', RESEARCH / 'validate_research.py').validate()}


def summary():
    catalog = read(HERE / 'catalog.json')
    used = {t for p in catalog['positions'] for t in p['role_type_ids']}
    return {'descriptions': len(catalog['positions']),
            'identifiable_descriptions': sum(p['record_kind'] == 'identifiable_position' for p in catalog['positions']),
            'pools': sum(p['record_kind'] != 'identifiable_position' for p in catalog['positions']),
            'role_templates': len(catalog['role_types']), 'used_role_templates': len(used),
            'mechanically_represented_families': len({t['family_id'] for t in catalog['role_types'] if t['id'] in used}),
            'contexts': len(catalog['bodies']), 'sources': len(catalog['sources']),
            'sources_by_access': dict(Counter(s['access_state'] for s in catalog['sources'])),
            'new_descriptions': 3, 'new_templates': 0, 'new_contexts': 2,
            'adopted_html_source_observations': 4, 'primary_title_sources': 2,
            'lifecycle_control_sources': 2, 'joint_source_observations_not_projected': 4,
            'approved_joint_admission_holds': JOINT_HOLDS,
            'new_source_reads': 0, 'coverage': dict(Counter(c['status'] for c in catalog['coverage'])),
            'continuing_holds': HOLDS, 'individual_identity_cases_approved': 0,
            'aliases_approved': 0, 'canonical_import': False}


def dependencies():
    return ([SCHEMA_PATH] + [PARENT / f for f in ('catalog.json', 'verification.json', 'batch-manifest.json', 'validate_batch.py')]
            + [safe(x['path']) for x in read(RESEARCH / 'verification.json')['files']]
            + [RESEARCH / 'verification.json'] + [HERE / f for f in INPUT_FILES] + [HERE / 'assemble_batch.py'])


def validate_manifest(manifest=None):
    errors = []
    try:
        manifest = supplied(manifest, 'batch-manifest.json')
        expected = {str(p.relative_to(ROOT)) for p in dependencies()}
        actual = [x['path'] for x in manifest['dependencies']]
        require(errors, set(actual) == expected and len(actual) == len(expected), 'manifest:dependency-set')
        for entry in manifest['dependencies']:
            require(errors, set(entry) == {'path', 'sha256'}, 'manifest:reference-fields')
            require(errors, sha(safe(entry['path'])) == entry['sha256'], 'manifest:hash:' + entry['path'])
        require(errors, exact(manifest['counts'], summary()), 'manifest:counts')
        require(errors, manifest['added_position_ids'] == POSITION_IDS, 'manifest:position-ids')
        require(errors, manifest['added_context_ids'] == BODY_IDS, 'manifest:context-ids')
        require(errors, manifest['continuing_holds'] == HOLDS, 'manifest:holds')
        require(errors, manifest['batch'] == 23 and manifest['recorded_on'] == DATE, 'manifest:batch-and-date')
        require(errors, manifest['approval_file'] == 'approval.json', 'manifest:approval-file')
    except INPUT_ERRORS as exc:
        errors.append('manifest:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_release(catalog=None):
    errors = validate_catalog(catalog, check_parent=False)
    checks = {'preservation': preservation()}
    errors.extend(checks['preservation']['errors'])
    for label, result in parent_gates().items():
        checks[label] = result
        if result.get('ok') is not True:
            errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
    errors.extend(validate_manifest())
    return {'ok': not errors, 'errors': errors, 'checks': checks, 'summary': summary() if not errors else None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=HERE / 'catalog.json')
    args = parser.parse_args()
    result = validate_release(read(args.catalog))
    print(json.dumps(result, indent=2))
    raise SystemExit(not result['ok'])
