"""Read-only release gate for the user-approved PS1–PS4 description application.

This gate preserves source-date meanings and the distinction between an
assistant recommendation, human approval, and bounded catalogue application.
It does not establish actual staffing, enduring office identity or powers.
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
PARENT = AREA / 'population-batch-20.2026-10-09'
RESEARCH = AREA / 'political-staff-review.2026-10-11'
SCHEMA_PATH = AREA / 'population-batch-16.2026-10-07/schema.json'
CORE = AREA / 'spine.v0.1.0'
DATE = '2026-10-11'
PARENT_SHA = 'db9ced515896f30f62432edec6648c3796c090dd2c3532f7f988f82ec1f119ad'
SCHEMA_SHA = '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'
RESEARCH_HASHES = {
    'recommendations.json': '98603751af21b6905adbc8057a116a5bc6735f8652c487d6678570c94b4a9098',
    'sources.json': '5b51ca2fb8e49f73c1585fa94cbb174ec59f85231c3247e0c540921cfa3070e5',
    'source-universes.json': '4557de846de7dfe63430114507377202a3a603d17b4d84e3754a5d0de76f3a3c',
    'scope.json': '886f3fe27d4039661185e2d996f97a8c879efa5cd1e1a81e364cadfcf86d069b',
    'gaps.json': '5452daac74dc38d9e20aa8c992254d7d5ff0c0a5a2123b26235460127132422f',
    'preservation-baseline.json': 'fa64c337be0a87f453c137ba663e99810432b87ebc1618c142d9e7efdc2a2af2',
    'verification.json': 'ea7bb19a586003a17a61ee998de3fe204357921b8b4c57221beee942b8fa4b7e',
}
INPUT_FILES = ('approval.json', 'preservation-baseline.json', 'additions.json',
               'source-adapters.json', 'application-ledger.json')
# Release seals are set after independent semantic validation of the inputs.
INPUT_HASHES = {
    'approval.json': '3bc92b10d5af3f6e58ecb3a7ca91b3bac5e91fc8b895302b838964f472689d3c',
    'preservation-baseline.json': '5a50c6e36adcb04b1f9a749a771592f475212633a303bd28273865f19843e7a1',
    'additions.json': 'cf9635493943956af32ea2e862fa47e82bccd328e0768cb02bea94ed780e6aec',
    'source-adapters.json': 'ed8a5c067ef6a99f3d66d9ada48586c5a12ccab38a478bd4bf402572dbd727a2',
    'application-ledger.json': 'f8392e90019bcace1a885a1669c93b532dd9411ecfa52724af91ace8b4be0358',
}
ACTOR = {'kind': 'assistant', 'role': 'P', 'human_review_claimed': False}
DECISIONS = ['PS1', 'PS2', 'PS3', 'PS4']
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652']
POSITION_IDS = [f'gpo-{n:04d}' for n in range(662, 666)]
BODY_IDS = ['gpb-0271', 'gpb-0272', 'gpb-0273']
SOURCE_IDS = ['b21-ps-s01', 'b21-ps-s02', 'b21-ps-s03', 'b21-ps-s04']
MAPPINGS = ['political_media_adviser', 'political_chief_of_staff', 'electorate_officer', 'electorate_officer']
BOUNDARIES = {'new_role_templates': 0, 'new_institutional_contexts': 3, 'holders_included': False,
              'aliases_approved': [], 'identity_cases_decided': 0, 'authority_edges_added': 0,
              'canonical_import': False, 'database_writes': False, 'outreach': 'prohibited',
              'mcp_deployment': False, 'new_source_reads_claimed': 0, 'prior_packages_unchanged': True}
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
    if not isinstance(value, str) or not value:
        raise ValueError('nonempty relative file reference required')
    if Path(value).is_absolute():
        raise ValueError('absolute reference prohibited')
    path = (base / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('out-of-repository dependency')
    return path


def pointer(document, value):
    if value == '':
        return document
    if not isinstance(value, str) or not value.startswith('/'):
        raise ValueError('JSON pointer required')
    for token in value[1:].split('/'):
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
    """Validate hash-bound local references without trusting path/pointer shape."""
    errors = []
    def walk(obj, where):
        if isinstance(obj, list):
            for index, child in enumerate(obj):
                walk(child, where + '/' + str(index))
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
            {'path': entry['path'], 'sha256': entry['sha256']} for entry in receipt['files']]
        expected_files.append({'path': str((RESEARCH / 'verification.json').relative_to(ROOT)),
                               'sha256': RESEARCH_HASHES['verification.json']})
        expected_receipts = previous['receipts'] + [{'path': str((RESEARCH / 'verification.json').relative_to(ROOT)),
                                                    'sha256': RESEARCH_HASHES['verification.json']}]
        for key, expected in [('prior_package_files', expected_files), ('receipts', expected_receipts),
                              ('canonical_files', previous['canonical_files'])]:
            actual = baseline[key]
            require(errors, sorted(actual, key=lambda x: x['path']) == sorted(expected, key=lambda x: x['path']), 'preservation:closed-universe:' + key)
            require(errors, len(actual) == len({x['path'] for x in actual}), 'preservation:unique:' + key)
            counts[key] = len(actual)
            if check_files:
                for ref in actual:
                    require(errors, set(ref) == {'path', 'sha256'}, 'preservation:reference-fields')
                    require(errors, sha(safe(ref['path'])) == ref['sha256'], 'preservation:hash:' + ref['path'])
        require(errors, baseline['recorded_on'] == DATE, 'preservation:date')
        require(errors, baseline['prior_receipt_errors'] == [], 'preservation:prior-errors')
        require(errors, baseline['recorded_receipt_references_checked'] == 412, 'preservation:receipt-reference-count')
        require(errors, counts == {'prior_package_files': 441, 'receipts': 29, 'canonical_files': 5}, 'preservation:counts')
        require(errors, exact(baseline['navigation_before'], receipt['preservation']['navigation_after'] if
                             'bytes' not in receipt['preservation']['navigation_after'] else
                             {k: v for k, v in receipt['preservation']['navigation_after'].items() if k != 'bytes'}), 'preservation:navigation-start')
        if check_files:
            require(errors, sha(PARENT / 'catalog.json') == PARENT_SHA, 'preservation:parent-catalogue')
    except INPUT_ERRORS as exc:
        errors.append('preservation:input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


def validate_application(approval, ledger, additions, documents=None):
    errors = []
    documents = research() if documents is None else documents
    proposals = documents['recommendations.json']['proposals']
    contexts = documents['recommendations.json']['contexts']
    sources = documents['sources.json']['observations']
    universes = documents['source-universes.json']
    require(errors, set(approval) == {'schema_version', 'recorded_on', 'approval_actor', 'recommendation_actor',
            'user_instruction', 'approved_recommendations', 'approved_decisions', 'scope', 'retained_holds', 'boundaries'}, 'approval:closed-fields')
    require(errors, set(ledger) == {'recorded_on', 'recommendation_actor', 'approval_actor', 'approval_ref', 'decisions',
            'contexts', 'source_universe_reconciliation', 'retained_holds', 'continuing_gaps_ref', 'coverage_note', 'boundaries'}, 'ledger:closed-fields')
    for obj, label in [(approval, 'approval'), (ledger, 'ledger')]:
        require(errors, obj['recorded_on'] == DATE, label + ':date')
        require(errors, obj['recommendation_actor'] == ACTOR, label + ':recommendation-actor')
        require(errors, obj['approval_actor'] == 'user', label + ':approval-actor')
        require(errors, obj['retained_holds'] == HOLDS, label + ':retained-holds')
        require(errors, exact(obj['boundaries'], BOUNDARIES), label + ':boundaries')
    require(errors, approval['user_instruction'] == 'PS1-PS4 approved', 'approval:literal-instruction')
    require(errors, approval['approved_decisions'] == DECISIONS, 'approval:four-decisions')
    require(errors, approval['approved_recommendations'] == frozen_ref('recommendations.json'), 'approval:recommendation-ref')
    require(errors, ledger['approval_ref'] == 'approval.json', 'ledger:approval-ref')
    require(errors, [x['decision_id'] for x in ledger['decisions']] == DECISIONS, 'ledger:four-decisions')
    for i, (row, proposal) in enumerate(zip(ledger['decisions'], proposals)):
        expected = {'decision_id': DECISIONS[i], 'decision': 'admit_source_description', 'approved_by': 'user',
                    'decision_applied': True, 'approved_on': DATE, 'new_position_id': POSITION_IDS[i],
                    'catalogue_record_created': True, 'title': proposal['title'],
                    'title_treatment': proposal['title_treatment'], 'description_kind': proposal['description_kind'],
                    'classification_qualifier': proposal['classification_qualifier'], 'body_id': BODY_IDS[min(i, 2)],
                    'role_type_id': MAPPINGS[i], 'position_form': 'organisational_job', 'function_facets': ['unknown'],
                    'recommendation_ref': frozen_ref('recommendations.json', '/proposals/' + str(i)),
                    'context_ref': frozen_ref('recommendations.json', '/contexts/' + str(min(i, 2))),
                    'accepted_scope': 'published_description_and_bounded_analytical_mapping_not_current_establishment',
                    'justification': proposal['justification'], 'date_observations': sources[i]['date_observations'],
                    'record_guards': proposal['record_guards']}
        for key, value in expected.items():
            require(errors, exact(row.get(key), value), 'ledger:' + DECISIONS[i] + ':' + key)
        require(errors, set(row) == set(expected) | {'remaining_limits', 'evidence'}, 'ledger:' + DECISIONS[i] + ':closed-fields')
        require(errors, proposal['limits'] in row['remaining_limits'] and contexts[min(i, 2)]['scope'] in row['remaining_limits'],
                'ledger:' + DECISIONS[i] + ':remaining-limits')
        expected_evidence = []
        for sid in proposal['source_ids']:
            index, source = next((j, s) for j, s in enumerate(sources) if s['id'] == sid)
            primary = sid == sources[i]['id']
            expected_evidence.append({'source_id': sid, 'catalogue_source_id': SOURCE_IDS[i] if primary else None,
                'role': 'primary_description_evidence' if primary else 'classification_context_only',
                'origin_ref': frozen_ref('sources.json', '/observations/' + str(index)),
                'locator': source['locator'], 'limits': source['limits']})
        require(errors, exact(row['evidence'], expected_evidence), 'ledger:' + DECISIONS[i] + ':exact-evidence')
    expected_contexts = [{'research_context_id': c['id'], 'new_body_id': BODY_IDS[i], 'label': c['label'],
        'origin_ref': frozen_ref('recommendations.json', '/contexts/' + str(i)), 'approved_by': 'user',
        'approved_via': c['depends_on'], 'applied': True, 'accepted_scope': c['scope'],
        'canonical_entity_id': None, 'identity_status': 'provisional'} for i, c in enumerate(contexts)]
    require(errors, exact(ledger['contexts'], expected_contexts), 'ledger:exact-contexts')
    reconciliation = ledger['source_universe_reconciliation']
    require(errors, set(reconciliation) == {'origin_ref', 'universes', 'occurrences', 'counts'}, 'ledger:reconciliation-fields')
    require(errors, reconciliation['origin_ref'] == frozen_ref('source-universes.json', ''), 'ledger:universe-origin')
    require(errors, len(reconciliation['universes']) == 4, 'ledger:four-universes')
    for i, (row, original) in enumerate(zip(reconciliation['universes'], universes['universes'])):
        expected = {'universe_id': original['id'], 'origin_ref': frozen_ref('source-universes.json', '/universes/' + str(i)),
                    'body_id': BODY_IDS[min(i, 2)], 'source_ids': original['source_ids'],
                    'expected_occurrences': original['expected_occurrences']}
        require(errors, set(row) == set(expected) | {'scope'}, 'ledger:universe-fields')
        for key, value in expected.items():
            require(errors, exact(row.get(key), value), 'ledger:universe:' + key)
    expected_occurrences = [{'occurrence_id': o['id'],
        'origin_ref': frozen_ref('source-universes.json', '/occurrences/' + str(i)),
        'proposal_id': o['proposal_id'], 'position_id': POSITION_IDS[DECISIONS.index(o['proposal_id'])],
        'application': 'admitted_once' if o['disposition'] == 'proposed_addition' else 'reconciled_repeat_no_additional_record',
        'duplicate_of': o['duplicate_of']} for i, o in enumerate(universes['occurrences'])]
    require(errors, exact(reconciliation['occurrences'], expected_occurrences), 'ledger:exact-occurrence-reconciliation')
    require(errors, reconciliation['counts'] == {'universes': 4, 'source_scoped_contexts': 3, 'selected_title_occurrences': 7,
            'admitted_descriptions': 4, 'repeated_mentions': 3, 'qualifier_observations_non_additive': 3}, 'ledger:reconciliation-counts')
    require(errors, ledger['continuing_gaps_ref'] == frozen_ref('gaps.json', '/items'), 'ledger:gap-reference')
    errors.extend(validate_refs(approval, 'approval-ref'))
    errors.extend(validate_refs(ledger, 'ledger-ref'))
    return errors


def validate_adapters(adapters, documents=None):
    errors = []
    documents = research() if documents is None else documents
    sources = documents['sources.json']['observations']
    proposals = documents['recommendations.json']['proposals']
    for key in ('new_source_reads_claimed', 'new_retrievals_claimed', 'new_attachment_inspections_claimed'):
        require(errors, exact(adapters[key], 0), 'adapters:' + key)
    require(errors, adapters['recorded_on'] == DATE, 'adapters:date')
    require(errors, [r['catalogue_source_id'] for r in adapters['adapters']] == SOURCE_IDS, 'adapters:four-primary')
    for i, (row, source) in enumerate(zip(adapters['adapters'], sources)):
        expected = {'catalogue_source_id': SOURCE_IDS[i], 'research_source_id': source['id'],
            'origin_ref': frozen_ref('sources.json', '/observations/' + str(i)),
            'original_access_state': 'html_read', 'original_read_on': DATE, 'original_attempted_on': DATE,
            'title_label_kind': 'research_label_not_verbatim_page_title', 'date_observations': source['date_observations'],
            'source_binary_archived': False, 'new_read_claimed': False, 'new_retrieval_claimed': False,
            'new_attachment_inspection_claimed': False, 'dates_establish_position_validity': False,
            'primary_claim_scope': 'existence_and_label_only', 'decision_id': DECISIONS[i], 'position_id': POSITION_IDS[i],
            'recommendation_ref': frozen_ref('recommendations.json', '/proposals/' + str(i)),
            'description_kind': proposals[i]['description_kind'], 'title_treatment': proposals[i]['title_treatment'],
            'classification_qualifier': proposals[i]['classification_qualifier'],
            'supplementary_refs': [{'research_source_id': s['id'], 'origin_ref': frozen_ref('sources.json', '/observations/' + str(j)),
                'claim_scope': 'classification_or_generic_context_only_not_position_existence'} for j, s in enumerate(sources)
                    if s['id'] in proposals[i]['source_ids'] and s['id'] != source['id']]}
        require(errors, exact(row, expected), 'adapters:exact-primary:' + str(i))
    require(errors, [r['research_source_id'] for r in adapters['controls_not_projected']] == [s['id'] for s in sources[4:]], 'adapters:controls-unprojected')
    require(errors, exact(adapters['unread_attachments'], documents['sources.json']['unread_attachments']), 'adapters:attachments-unread')
    require(errors, adapters['unread_attachments_ref'] == frozen_ref('sources.json', '/unread_attachments'), 'adapters:attachments-ref')
    errors.extend(validate_refs(adapters, 'adapter-ref'))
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
        errors.extend('schema:' + e.json_path + ':' + str(e.validator) + ':' + e.message[:300]
                      for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(catalog))
        for key in parent.keys() - {'positions', 'bodies', 'sources', 'coverage', 'created_on'}:
            require(errors, exact(catalog[key], parent[key]), 'inheritance:' + key)
        require(errors, catalog['created_on'] == DATE, 'catalogue:snapshot-date')
        require(errors, set(additions) == {'positions', 'role_types', 'bodies', 'sources'}, 'additions:closed-fields')
        require(errors, additions['role_types'] == [], 'additions:no-template-changes')
        for key, start, total in [('positions', 661, 665), ('bodies', 270, 273), ('sources', 667, 671)]:
            require(errors, exact(catalog[key][:start], parent[key]), 'inheritance:' + key)
            require(errors, exact(catalog[key][start:], additions[key]), 'additions:' + key)
            require(errors, len(catalog[key]) == total, 'catalogue:count:' + key)
        proposals = documents['recommendations.json']['proposals']
        sources = documents['sources.json']['observations']
        contexts = documents['recommendations.json']['contexts']
        require(errors, [p['id'] for p in additions['positions']] == POSITION_IDS, 'positions:closed-four')
        require(errors, [b['id'] for b in additions['bodies']] == BODY_IDS, 'bodies:closed-three')
        require(errors, [s['id'] for s in additions['sources']] == SOURCE_IDS, 'sources:closed-four-primary')
        for i, (row, proposal) in enumerate(zip(additions['positions'], proposals)):
            expected = {'id': POSITION_IDS[i], 'title': proposal['title'], 'body_id': BODY_IDS[min(i, 2)],
                        'jurisdiction_id': 'AU', 'government_level': 'commonwealth',
                        'record_kind': 'identifiable_position', 'position_form': 'organisational_job',
                        'role_type_ids': [MAPPINGS[i]], 'function_facets': ['unknown'],
                        'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
                        'canonical_entity_id': None, 'existence_basis': 'public_source_description',
                        'current_status': 'not_assessed', 'vacancy_status': 'not_assessed', 'observed_on': DATE,
                        'valid_from': None, 'valid_to': None, 'capacity': None, 'pool_boundary': None,
                        'review_status': 'unreviewed'}
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'position:' + DECISIONS[i] + ':' + key)
            require(errors, len(row['evidence']) == 1 and row['evidence'][0]['source_id'] == SOURCE_IDS[i]
                    and row['evidence'][0]['claim_scope'] == 'existence_and_label_only'
                    and bool(row['evidence'][0]['locator']), 'position:' + DECISIONS[i] + ':primary-evidence')
            require(errors, proposal['limits'] in row['limitations'], 'position:' + DECISIONS[i] + ':source-limits')
        for i, (row, context) in enumerate(zip(additions['bodies'], contexts)):
            expected = {'id': BODY_IDS[i], 'label': context['label'], 'jurisdiction_id': 'AU',
                        'context_kind': 'institutional_context', 'canonical_entity_id': None,
                        'source_ids': ['b21-' + s for s in context['source_ids']], 'identity_status': 'provisional'}
            require(errors, exact(row, expected), 'body:' + context['id'] + ':exact-context')
        for i, row in enumerate(additions['sources']):
            original = sources[i]
            for key, value in {'id': SOURCE_IDS[i], 'url': original['url'], 'title': original['label'],
                               'publisher': original['publisher'], 'accessed_on': DATE,
                               'access_state': 'html_read', 'locator': original['locator']}.items():
                require(errors, exact(row.get(key), value), 'source:' + original['id'] + ':' + key)
            require(errors, original['limits'] in row['limits'], 'source:' + original['id'] + ':source-limits')
        expected_coverage = copy.deepcopy(parent['coverage'])
        cell = next(c for c in expected_coverage if (c['jurisdiction_id'], c['domain']) == ('AU', 'political_executive'))
        cell['record_ids'].extend(POSITION_IDS)
        cell['source_ids'].extend(x for x in SOURCE_IDS if x not in cell['source_ids'])
        require(errors, exact(catalog['coverage'], expected_coverage), 'coverage:exact-append-only-one-cell')
        errors.extend(validate_application(approval, ledger, additions, documents))
        errors.extend(validate_adapters(adapters, documents))
        assembler = module('b21_assembler', HERE / 'assemble_batch.py')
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
            errors.extend(module('b21_core', CORE / 'validate.py').validate_catalog(projected, read(CORE / 'schema.json')))
        if check_parent:
            for label, result in parent_gates().items():
                if result.get('ok') is not True:
                    errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
    except INPUT_ERRORS as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def parent_gates():
    return {'parent_batch20': module('b21_parent_gate', PARENT / 'validate_batch.py').validate_release(),
            'frozen_political_staff_review': module('b21_research_gate', RESEARCH / 'validate_research.py').validate()}


def summary():
    catalog = read(HERE / 'catalog.json')
    used = {t for p in catalog['positions'] for t in p['role_type_ids']}
    return {'descriptions': len(catalog['positions']),
            'identifiable_descriptions': sum(r['record_kind'] == 'identifiable_position' for r in catalog['positions']),
            'pools': sum(r['record_kind'] != 'identifiable_position' for r in catalog['positions']),
            'role_templates': len(catalog['role_types']), 'used_role_templates': len(used),
            'mechanically_represented_families': len({t['family_id'] for t in catalog['role_types'] if t['id'] in used}),
            'contexts': len(catalog['bodies']), 'sources': len(catalog['sources']),
            'sources_by_access': dict(Counter(r['access_state'] for r in catalog['sources'])),
            'new_descriptions': 4, 'new_templates': 0, 'new_contexts': 3,
            'adopted_html_source_observations': 4, 'generic_controls_not_projected': 6,
            'new_source_reads': 0, 'coverage': dict(Counter(r['status'] for r in catalog['coverage'])),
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
        require(errors, manifest['continuing_holds'] == HOLDS, 'manifest:holds')
        require(errors, manifest['batch'] == 21 and manifest['recorded_on'] == DATE, 'manifest:batch-and-date')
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
