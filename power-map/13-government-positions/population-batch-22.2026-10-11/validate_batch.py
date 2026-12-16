"""Read-only gate for the approved DP1-DP7 diplomacy description application.

Approval is not identity resolution, accreditation, currentness or a finding of
legal establishment. This gate binds the frozen research and its source scopes.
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
PARENT = AREA / 'population-batch-21.2026-10-11'
RESEARCH = AREA / 'diplomacy-review.2026-10-11'
SCHEMA_PATH = AREA / 'population-batch-16.2026-10-07/schema.json'
CORE = AREA / 'spine.v0.1.0'
DATE = '2026-10-11'
PARENT_SHA = 'cbc02a19ae45b1b2c835bd51c1274dfca2ee3c1979044d9f3c6bcc32c293a174'
SCHEMA_SHA = '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'
RESEARCH_HASHES = {
    'recommendations.json': 'f0a5788cf49f66f82de3d7df5cb24713f62c73619d9b2f7c2514569183404a2b',
    'sources.json': '2c78e3e46b6f31dba02d94ca79f4ae117a4a633059672df6fdb7bb488d9b682f',
    'source-universes.json': 'e2f33409444e6f8c058329d924d9dd05b715790af5fad7c4c22815ee27215139',
    'scope.json': '00ed930a58b3aabcdf772f0c4a808e63522a492010d32fdd1139b5ffd64c5602',
    'gaps.json': '875f35bef127d113c2b4cfc0380115cca78de7e71e10774e8142634439bbd827',
    'preservation-baseline.json': '849d705d35eb999532711d395719a333edc7634d2aa08e180983f897f9863fba',
    'verification.json': '95e56b06cc99659e1d07733bea7b7c6bd9e336a7616a366e480113f29d68665e',
}
INPUT_FILES = ('approval.json', 'preservation-baseline.json', 'additions.json',
               'source-adapters.json', 'application-ledger.json')
# Populated only after independent semantic comparison, before the release gate.
INPUT_HASHES = {
    'approval.json': '3446adac14cbac8e75812ef28bc84fcecce783d1673680f3db13771764841c72',
    'preservation-baseline.json': '8ce5fc04b7f68b78996248e7b836a74234ca37130e2be4081e44431cef5ab48b',
    'additions.json': 'd338c1e4327b8c96a218a2a03f2186080eb555015d11f224a6f753bd6e9ef64c',
    'source-adapters.json': 'c228a76560cf509e74610e9ae0086613c690cdd5f96f66c42c5353ca8bceea69',
    'application-ledger.json': '2f2effb4f4d8d9aa5a376644fb96c937cd72f18d0a500ffd1af011d97c242cbe',
}
ACTOR = {'kind': 'assistant', 'role': 'P', 'human_review_claimed': False}
DECISIONS = [f'DP{i}' for i in range(1, 8)]
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652']
POSITION_IDS = [f'gpo-{i:04d}' for i in range(666, 673)]
BODY_IDS = [f'gpb-{i:04d}' for i in range(274, 278)]
CONTEXT_INDEX = [0, 0, 1, 1, 2, 2, 3]
SOURCE_IDS = [f'b22-dp-s{i:02d}' for i in list(range(1, 11)) + [16]]
PRIMARY_SOURCE_IDS = SOURCE_IDS[:4]
MAPPINGS = ['ambassador', 'diplomatic_mission_deputy', 'high_commissioner',
            'diplomatic_mission_deputy', 'permanent_representative',
            'diplomatic_mission_deputy', 'consul_general']
BOUNDARIES = {'new_role_templates': 0, 'new_institutional_contexts': 4, 'holders_included': False,
              'aliases_approved': [], 'identity_cases_decided': 0, 'authority_edges_added': 0,
              'canonical_import': False, 'database_writes': False, 'outreach': 'prohibited',
              'mcp_deployment': False, 'new_source_reads_claimed': 0, 'prior_packages_unchanged': True,
              'formal_accreditation_established': False}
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
        # RFC 6901 only defines ~0 and ~1; reject otherwise ambiguous escapes.
        remaining = token.replace('~0', '').replace('~1', '')
        if '~' in remaining:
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
        require(errors, baseline['recorded_receipt_references_checked'] == 432, 'preservation:receipt-reference-count')
        require(errors, counts == {'prior_package_files': 463, 'receipts': 31, 'canonical_files': 5}, 'preservation:counts')
        before = {k: v for k, v in receipt['preservation']['navigation_after'].items() if k != 'bytes'}
        require(errors, exact(baseline['navigation_before'], before), 'preservation:navigation-start')
        if check_files:
            require(errors, sha(PARENT / 'catalog.json') == PARENT_SHA, 'preservation:parent-catalogue')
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
                'user_instruction', 'approved_recommendations', 'approved_decisions', 'scope', 'retained_holds', 'boundaries'}, 'approval:closed-fields')
        require(errors, set(ledger) == {'recorded_on', 'recommendation_actor', 'approval_actor', 'approval_ref', 'decisions',
                'contexts', 'source_universe_reconciliation', 'retained_holds', 'continuing_gaps_ref', 'coverage_note', 'boundaries'}, 'ledger:closed-fields')
        require(errors, approval['schema_version'] == '0.1.0', 'approval:schema-version')
        for obj, label in [(approval, 'approval'), (ledger, 'ledger')]:
            require(errors, obj['recorded_on'] == DATE, label + ':date')
            require(errors, exact(obj['recommendation_actor'], ACTOR), label + ':recommendation-actor')
            require(errors, obj['approval_actor'] == 'user', label + ':approval-actor')
            require(errors, obj['retained_holds'] == HOLDS, label + ':retained-holds')
            require(errors, exact(obj['boundaries'], BOUNDARIES), label + ':boundaries')
        require(errors, approval['user_instruction'] == 'DP1-DP7 approved', 'approval:literal-instruction')
        require(errors, approval['approved_decisions'] == DECISIONS, 'approval:seven-decisions')
        require(errors, approval['approved_recommendations'] == frozen_ref('recommendations.json'), 'approval:recommendation-ref')
        require(errors, ledger['approval_ref'] == 'approval.json', 'ledger:approval-ref')
        require(errors, [d['decision_id'] for d in ledger['decisions']] == DECISIONS, 'ledger:seven-decisions')
        for i, (row, proposal) in enumerate(zip(ledger['decisions'], proposals)):
            ci = CONTEXT_INDEX[i]
            si, source = next((j, s) for j, s in enumerate(sources) if s['id'] == proposal['source_id'])
            expected = {'decision_id': DECISIONS[i], 'decision': 'admit_source_description', 'approved_by': 'user',
                        'decision_applied': True, 'approved_on': DATE, 'new_position_id': POSITION_IDS[i],
                        'catalogue_record_created': True, 'title': proposal['title'],
                        'title_treatment': 'Exact frozen selected role phrase; personal prefixes/suffixes excluded. Compound title components remain one description, with no permanent alias or separate-office inference.',
                        'body_id': BODY_IDS[ci], 'role_type_id': MAPPINGS[i],
                        'position_form': 'office', 'position_form_basis': proposal['position_form_basis'],
                        'function_facets': ['unknown'],
                        'recommendation_ref': frozen_ref('recommendations.json', '/proposals/' + str(i)),
                        'context_ref': frozen_ref('recommendations.json', '/contexts/' + str(ci)),
                        'accepted_scope': 'published_description_and_bounded_analytical_mapping_not_current_establishment',
                        'justification': proposal['rationale'], 'date_observations': source['date_observations'],
                        'record_guards': proposal['record_guards'],
                        'evidence': [{'source_id': source['id'], 'catalogue_source_id': 'b22-' + source['id'],
                            'role': 'primary_description_evidence',
                            'origin_ref': frozen_ref('sources.json', '/observations/' + str(si)),
                            'locator': proposal['locator'], 'limits': source['limits']}]}
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'ledger:' + DECISIONS[i] + ':' + key)
            require(errors, set(row) == set(expected) | {'remaining_limits'}, 'ledger:' + DECISIONS[i] + ':closed-fields')
            require(errors, proposal['limits'] in row['remaining_limits'] and contexts[ci]['scope'] in row['remaining_limits'],
                    'ledger:' + DECISIONS[i] + ':remaining-limits')
        expected_contexts = [{'research_context_id': c['id'], 'new_body_id': BODY_IDS[i], 'label': c['label'],
            'origin_ref': frozen_ref('recommendations.json', '/contexts/' + str(i)), 'approved_by': 'user',
            'approved_via': c['depends_on'], 'applied': True, 'accepted_scope': c['scope'],
            'canonical_entity_id': None, 'identity_status': 'provisional', 'frozen_context': c}
            for i, c in enumerate(contexts)]
        require(errors, exact(ledger['contexts'], expected_contexts), 'ledger:exact-contexts-and-geography')
        reconciliation = ledger['source_universe_reconciliation']
        require(errors, set(reconciliation) == {'origin_ref', 'universes', 'occurrences', 'counts'}, 'ledger:reconciliation-fields')
        require(errors, reconciliation['origin_ref'] == frozen_ref('source-universes.json', ''), 'ledger:universe-origin')
        require(errors, len(reconciliation['universes']) == 4, 'ledger:four-universes')
        for i, (row, original) in enumerate(zip(reconciliation['universes'], universes['universes'])):
            expected = {'universe_id': original['id'], 'origin_ref': frozen_ref('source-universes.json', '/universes/' + str(i)),
                        'body_id': BODY_IDS[i], 'source_ids': original['source_ids'],
                        'expected_occurrences': original['expected_occurrences']}
            require(errors, set(row) == set(expected) | {'scope'}, 'ledger:universe-fields')
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'ledger:universe:' + key)
        expected_occurrences = [{'occurrence_id': o['id'],
            'origin_ref': frozen_ref('source-universes.json', '/occurrences/' + str(i)),
            'proposal_id': o['proposal_id'], 'position_id': POSITION_IDS[i],
            'application': 'admitted_once', 'duplicate_of': None} for i, o in enumerate(universes['occurrences'])]
        require(errors, exact(reconciliation['occurrences'], expected_occurrences), 'ledger:exact-occurrence-reconciliation')
        require(errors, exact(reconciliation['counts'], {'universes': 4, 'source_scoped_contexts': 4,
                'selected_title_occurrences': 7, 'admitted_descriptions': 7, 'repeated_mentions': 0}), 'ledger:reconciliation-counts')
        require(errors, ledger['continuing_gaps_ref'] == frozen_ref('gaps.json', '/gaps'), 'ledger:gap-reference')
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
                'unread_attachments', 'unread_attachments_ref', 'limits'}, 'adapters:closed-fields')
        for key in ('new_source_reads_claimed', 'new_retrievals_claimed', 'new_attachment_inspections_claimed'):
            require(errors, exact(adapters[key], 0), 'adapters:' + key)
        require(errors, adapters['recorded_on'] == DATE, 'adapters:date')
        require(errors, [r['catalogue_source_id'] for r in adapters['adapters']] == SOURCE_IDS, 'adapters:eleven-unique-sources')
        selected = [(i, s) for i, s in enumerate(sources) if 'b22-' + s['id'] in SOURCE_IDS]
        for row, (index, source) in zip(adapters['adapters'], selected):
            primary = 'b22-' + source['id'] in PRIMARY_SOURCE_IDS
            related = [i for i, p in enumerate(proposals) if p['source_id'] == source['id']]
            expected = {'catalogue_source_id': 'b22-' + source['id'], 'research_source_id': source['id'],
                'origin_ref': frozen_ref('sources.json', '/observations/' + str(index)),
                'original_access_state': 'html_read', 'original_read_on': DATE, 'original_attempted_on': DATE,
                'title_label_kind': 'research_label_not_verbatim_page_title',
                'date_observations': source['date_observations'],
                'source_publication_date': source['source_publication_date'], 'source_updated_date': source['source_updated_date'],
                'source_binary_archived': False, 'new_read_claimed': False, 'new_retrieval_claimed': False,
                'new_attachment_inspection_claimed': False, 'dates_establish_position_validity': False,
                'primary_claim_scope': 'existence_and_label_only' if primary else 'context_or_service_scope_only_not_position_existence',
                'position_existence_evidence': primary,
                'decision_ids': [DECISIONS[i] for i in related], 'position_ids': [POSITION_IDS[i] for i in related],
                'body_ids': [BODY_IDS[i] for i, c in enumerate(contexts) if source['id'] in c['source_ids']],
                'recommendation_refs': [frozen_ref('recommendations.json', '/proposals/' + str(i)) for i in related]}
            require(errors, exact(row, expected), 'adapters:exact-source:' + source['id'])
        require(errors, len(adapters['context_projections']) == 4, 'adapters:four-context-projections')
        geography_fields = ('host_location', 'representation_target', 'representation_target_kind',
                            'representation_target_basis', 'formal_accreditation', 'consular_district',
                            'legal_identity_status', 'employment_status', 'collective_coverage_caution', 'service_area')
        for i, (row, context) in enumerate(zip(adapters['context_projections'], contexts)):
            expected = {'body_id': BODY_IDS[i], 'research_context_id': context['id'],
                'origin_ref': frozen_ref('recommendations.json', '/contexts/' + str(i)),
                'context_kind': context['kind'], 'jurisdiction_id': 'AU', 'source_scope': context['scope'],
                'depends_on': context['depends_on'], 'research_source_ids': context['source_ids'],
                'catalogue_source_ids': ['b22-' + sid for sid in context['source_ids']],
                'identity_status': 'provisional', 'holder_retained': False, 'enduring_identity_established': False,
                'complete_establishment_claimed': False, 'geography_creates_jurisdiction_node': False,
                'authority_edges_created': False}
            expected.update({field: context[field] for field in geography_fields if field in context})
            require(errors, set(row) == set(expected) | {'limitations'}, 'adapters:context-fields:' + context['id'])
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'adapters:context:' + context['id'] + ':' + key)
            require(errors, context['scope'] in row['limitations'], 'adapters:context-limits:' + context['id'])
            if 'normalization_note' in context['host_location']:
                require(errors, context['host_location']['normalization_note'] in row['limitations'], 'adapters:un-normalization-note')
        expected_controls = [{'research_source_id': s['id'],
                'origin_ref': frozen_ref('sources.json', '/observations/' + str(i)),
                'claim_summary': s['claim_summary'], 'limits': s['limits'],
                'reason': 'Corroborating wording or temporal control remains frozen reference-only; not a new source read, catalogue observation, position or alias decision.'}
                for i, s in enumerate(sources) if 'b22-' + s['id'] not in SOURCE_IDS]
        require(errors, exact(adapters['controls_not_projected'], expected_controls), 'adapters:five-controls-unprojected')
        require(errors, exact(adapters['unread_attachments'], documents['sources.json']['unread_attachments']), 'adapters:attachments-unread')
        require(errors, adapters['unread_attachments_ref'] == frozen_ref('sources.json', '/unread_attachments'), 'adapters:attachments-ref')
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
        parent = read(PARENT / 'catalog.json')
        documents = research()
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
        for key in parent.keys() - {'positions', 'bodies', 'sources', 'coverage', 'created_on'}:
            require(errors, exact(catalog[key], parent[key]), 'inheritance:' + key)
        require(errors, catalog['created_on'] == DATE, 'catalogue:snapshot-date')
        require(errors, set(additions) == {'positions', 'role_types', 'bodies', 'sources'}, 'additions:closed-fields')
        require(errors, additions['role_types'] == [], 'additions:no-template-changes')
        for key, start, total in [('positions', 665, 672), ('bodies', 273, 277), ('sources', 671, 682)]:
            require(errors, exact(catalog[key][:start], parent[key]), 'inheritance:' + key)
            require(errors, exact(catalog[key][start:], additions[key]), 'additions:' + key)
            require(errors, len(catalog[key]) == total, 'catalogue:count:' + key)
        proposals = documents['recommendations.json']['proposals']
        sources = {s['id']: s for s in documents['sources.json']['observations']}
        contexts = documents['recommendations.json']['contexts']
        require(errors, [p['id'] for p in additions['positions']] == POSITION_IDS, 'positions:closed-seven')
        require(errors, [b['id'] for b in additions['bodies']] == BODY_IDS, 'bodies:closed-four')
        require(errors, [s['id'] for s in additions['sources']] == SOURCE_IDS, 'sources:closed-eleven')
        for i, (row, proposal) in enumerate(zip(additions['positions'], proposals)):
            expected = {'id': POSITION_IDS[i], 'title': proposal['title'], 'body_id': BODY_IDS[CONTEXT_INDEX[i]],
                        'jurisdiction_id': 'AU', 'government_level': 'commonwealth',
                        'record_kind': 'identifiable_position', 'position_form': 'office',
                        'role_type_ids': [MAPPINGS[i]], 'function_facets': ['unknown'],
                        'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
                        'canonical_entity_id': None, 'existence_basis': 'public_source_description',
                        'current_status': 'not_assessed', 'vacancy_status': 'not_assessed', 'observed_on': DATE,
                        'valid_from': None, 'valid_to': None, 'capacity': None, 'pool_boundary': None,
                        'review_status': 'unreviewed'}
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'position:' + DECISIONS[i] + ':' + key)
            expected_evidence = [{'source_id': 'b22-' + proposal['source_id'],
                                  'locator': proposal['locator'], 'claim_scope': 'existence_and_label_only'}]
            require(errors, exact(row['evidence'], expected_evidence), 'position:' + DECISIONS[i] + ':primary-evidence')
            require(errors, proposal['limits'] in row['limitations'], 'position:' + DECISIONS[i] + ':source-limits')
        for i, (row, context) in enumerate(zip(additions['bodies'], contexts)):
            expected = {'id': BODY_IDS[i], 'label': context['label'], 'jurisdiction_id': 'AU',
                        'context_kind': 'institutional_context', 'canonical_entity_id': None,
                        'source_ids': ['b22-' + s for s in context['source_ids']], 'identity_status': 'provisional'}
            require(errors, exact(row, expected), 'body:' + context['id'] + ':exact-context')
        for row in additions['sources']:
            original = sources[row['id'].removeprefix('b22-')]
            for key, value in {'id': 'b22-' + original['id'], 'url': original['url'], 'title': original['label'],
                               'publisher': original['publisher'], 'accessed_on': DATE,
                               'access_state': 'html_read', 'locator': original['locator'],
                               'scope': original['claim_summary']}.items():
                require(errors, exact(row.get(key), value), 'source:' + original['id'] + ':' + key)
            require(errors, original['limits'] in row['limits'], 'source:' + original['id'] + ':source-limits')
        expected_coverage = copy.deepcopy(parent['coverage'])
        cell = next(c for c in expected_coverage if (c['jurisdiction_id'], c['domain']) == ('AU', 'diplomacy'))
        cell.update(status='sampled', record_ids=POSITION_IDS, source_ids=PRIMARY_SOURCE_IDS)
        actual_cell = next(c for c in catalog['coverage'] if (c['jurisdiction_id'], c['domain']) == ('AU', 'diplomacy'))
        require(errors, isinstance(actual_cell['next_action'], str) and bool(actual_cell['next_action'].strip()), 'coverage:bounded-next-action')
        cell['next_action'] = actual_cell['next_action']
        require(errors, exact(catalog['coverage'], expected_coverage), 'coverage:exact-one-cell-change')
        errors.extend(validate_application(approval, ledger, additions, documents))
        errors.extend(validate_adapters(adapters, documents))
        assembler = module('b22_assembler', HERE / 'assemble_batch.py')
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
            errors.extend(module('b22_core', CORE / 'validate.py').validate_catalog(projected, read(CORE / 'schema.json')))
        if check_parent:
            for label, result in parent_gates().items():
                if result.get('ok') is not True:
                    errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
    except INPUT_ERRORS as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def parent_gates():
    return {'parent_batch21': module('b22_parent_gate', PARENT / 'validate_batch.py').validate_release(),
            'frozen_diplomacy_review': module('b22_research_gate', RESEARCH / 'validate_research.py').validate()}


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
            'new_descriptions': 7, 'new_templates': 0, 'new_contexts': 4,
            'adopted_html_source_observations': 11, 'primary_title_sources': 4,
            'context_control_sources': 7, 'corroborating_controls_not_projected': 5,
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
        require(errors, manifest['batch'] == 22 and manifest['recorded_on'] == DATE, 'manifest:batch-and-date')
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
