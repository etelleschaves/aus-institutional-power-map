"""Read-only validation of a pending conceptual design, not a typed sidecar.

The examples preserve frozen research observations and demonstrate constraints;
passing this gate does not approve the design or admit the four held classes.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
ROOT = HERE.parents[2]
PARENT = AREA / 'population-batch-23.2026-10-12'
RESEARCH = AREA / 'joint-inquiry-review.2026-10-12'
DATE = '2026-10-12'
PARENT_RECEIPT_SHA = 'a706d25b736782ff66cae857cbe17313899bac7c61bc2a999582e3d9fb4fd232'
CATALOGUE_SHA = '6ea46a420ce50cc34bf6858051460bc457f8323d86189182b7dcdff3f60c1ba8'
RESEARCH_HASHES = {
    'recommendations.json': 'ba07c3d1da1edfdad83e7b43ee0fce045b9df8274a2989b033aed47fdf464263',
    'sources.json': '29cc7ce0d2cadd7d33c830640dfad75d3d90a6e92ccd1385aa509d23bd9be55c',
    'source-universes.json': 'a4f19b7c9a3e12f3dc280406725d97239446c893f0f155f5441fe4950172379a',
    'gaps.json': 'c5c0f17e7027aacc3fa852ecc9d6d6168d0f88037c704f1fc8d6ea77f679bca2',
}
INPUT_FILES = ('model-proposal.json', 'worked-examples.json', 'preservation-baseline.json')
# Sealed after the independent semantic/conceptual and frozen-data audits.
INPUT_HASHES = {
    'model-proposal.json': '78f2d1144c36c01a52a0f54e0f738dd503a5aeaf067f9c41f2be74fd6ffb062c',
    'worked-examples.json': 'c233ce79f8316511d6b862dd30302e8d6253b902ce2b147dfe160d662b193341',
    'preservation-baseline.json': 'faf56f5b856af0ff66da5147fbd32621a996ac935d51b9507d1dc70604cea797',
}
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652',
         'JI1', 'JI2', 'JI3', 'JI4']
LAYERS = ['arrangement_description', 'participant_scope_assertion',
          'underlying_office_reference', 'role_capacity_description']
BOUNDARIES = dict(catalogue_changed=False, catalogue_descriptions=675,
    catalogue_contexts=279, catalogue_sources=686, schema_changed=False,
    canonical_changed=False, coverage_cells_changed=0, new_position_ids_allocated=False,
    new_context_ids_allocated=False, new_jurisdiction_nodes=0, holders_included=False,
    accepted_underlying_office_links=0, actual_appointments_asserted=0,
    authority_edges_added=0, identity_cases_decided=0, aliases_approved=0,
    current_law_certified=False, new_source_reads_claimed=0, database_writes=False,
    outreach='prohibited', mcp_deployment=False, holds_released=[])
COUNTS = dict(illustrative_arrangement_descriptions=2, participant_scope_assertions=2,
    held_role_class_examples=4, selected_occurrences_reused=4, actual_assignments=0,
    accepted_office_links=0, new_catalogue_records=0, new_coverage_cells=0,
    independently_occupied_posts=None)
INPUT_ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(actual, expected):
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)


def require(errors, condition, message):
    if not condition:
        errors.append(message)


def fields(errors, value, names, label):
    require(errors, isinstance(value, dict) and set(value) == set(names.split()), label + ':closed-fields')


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def safe(value):
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise ValueError('repository-relative path required')
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('reference escapes repository')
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
                raise ValueError('invalid array index')
            document = document[int(token)]
        elif isinstance(document, dict):
            document = document[token]
        else:
            raise ValueError('pointer traverses scalar')
    return document


def ref(path, digest, where=''):
    return dict(path=str(path.relative_to(ROOT)), sha256=digest, pointer=where)


def research_ref(name, where=''):
    return ref(RESEARCH / name, RESEARCH_HASHES[name], where)


def validate_refs(value, label='references'):
    errors, cache = [], {}
    def walk(obj, where):
        if isinstance(obj, list):
            for i, child in enumerate(obj):
                walk(child, where + '/' + str(i))
        elif isinstance(obj, dict):
            if 'path' in obj or 'pointer' in obj or 'sha256' in obj:
                try:
                    fields(errors, obj, 'path sha256 pointer', where)
                    path = safe(obj['path'])
                    if path not in cache:
                        cache[path] = (sha(path), read(path))
                    digest, document = cache[path]
                    require(errors, digest == obj['sha256'], where + ':hash')
                    pointer(document, obj['pointer'])
                except INPUT_ERRORS as exc:
                    errors.append(where + ':invalid:' + type(exc).__name__)
            for key, child in obj.items():
                walk(child, where + '/' + key)
    walk(value, label)
    return errors


def validate_model(model=None):
    errors = []
    try:
        model = read(HERE / 'model-proposal.json') if model is None else model
        fields(errors, model, 'document_type design_version recorded_on status recommendation_actor approval_actor applied scope base_catalogue inputs retained_holds boundaries alternatives components cross_cutting_controls decisions next_gates deferred_gap_ids gap_disposition', 'model')
        require(errors, model['document_type'] == 'joint_arrangement_design_proposal' and
                model['design_version'] == '0.1.0' and model['recorded_on'] == DATE, 'model:document')
        require(errors, model['status'] == 'pending_user_design_review' and model['approval_actor'] is None
                and model['applied'] is False, 'model:no-approval-or-application')
        require(errors, exact(model['recommendation_actor'], dict(kind='assistant', role='P',
                human_review_claimed=False)), 'model:assistant-not-human-review')
        require(errors, model['retained_holds'] == HOLDS, 'model:eleven-holds')
        require(errors, exact(model['boundaries'], BOUNDARIES), 'model:boundaries')
        require(errors, model['base_catalogue'] == ref(PARENT / 'catalog.json', CATALOGUE_SHA), 'model:base-catalogue')
        expected_inputs = dict(recommendations=research_ref('recommendations.json'),
            sources=research_ref('sources.json'), universes=research_ref('source-universes.json'),
            gaps=research_ref('gaps.json'), catalogue=ref(PARENT / 'catalog.json', CATALOGUE_SHA),
            approval=ref(PARENT / 'approval.json', 'ae40cd5f5d021c2bb508c2c571f87504b965442c70ff3392280169a86fa034b2'),
            schema=ref(AREA / 'population-batch-16.2026-10-07/schema.json',
                '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'),
            continuity=ref(AREA / 'review-application.2026-10-07/continuity-schema.v0.2.0.json',
                '451331feb64bd40b3fdc492c1f6a2a3175fc357a2c2f2e8548c68dd0bfc4d419'))
        require(errors, model['inputs'] == expected_inputs, 'model:exact-frozen-inputs')
        require(errors, [r['id'] for r in model['alternatives']] ==
                ['status_quo', 'jurisdiction_array', 'research_sidecar'], 'model:alternatives')
        require(errors, [r['disposition'] for r in model['alternatives']] ==
                ['safe_fallback', 'not_recommended', 'recommended'], 'model:sidecar-not-migration')
        for row in model['alternatives']:
            fields(errors, row, 'id disposition benefit cost', 'alternative')
            require(errors, nonempty(row['benefit']) and nonempty(row['cost']), 'alternative:tradeoff')
        require(errors, [r['id'] for r in model['components']] == LAYERS, 'model:four-layers')
        for row in model['components']:
            fields(errors, row, 'id purpose proposed_fields invariants', 'component')
            require(errors, nonempty(row['purpose']) and len(row['invariants']) == 3
                and all(nonempty(x) for x in row['invariants'])
                and len(row['proposed_fields']) == len(set(row['proposed_fields']))
                and len(row['proposed_fields']) >= 5, 'component:proposal-not-record')
        controls = model['cross_cutting_controls']
        fields(errors, controls, 'rule_contract assignment_contract evidence_contract temporal_contract identity_contract counting_contract coverage_contract query_contract capabilities_not_implemented', 'controls')
        require(errors, controls['capabilities_not_implemented'] == ['typed_sidecar_schema',
            'persistent_sidecar_registry', 'read_only_query_application', 'consumer_integration',
            'schema_migration', 'hold_release'], 'model:no-implemented-capabilities')
        for key, value in controls.items():
            if key.endswith('_contract'):
                require(errors, nonempty(value), 'controls:' + key)
        require(errors, [r['id'] for r in model['decisions']] == [f'JM{i}' for i in range(1, 9)], 'model:eight-choices')
        for row in model['decisions']:
            fields(errors, row, 'id title recommendation rationale tradeoff evidence_refs status approval_actor applied approval_effect', row['id'])
            require(errors, row['status'] == 'pending_user_design_review' and row['approval_actor'] is None
                    and row['applied'] is False, row['id'] + ':not-approved-or-applied')
            require(errors, row['approval_effect'] == 'Accept this design direction only; implementation and individual case/application approval remain separate.', row['id'] + ':bounded-effect')
            require(errors, len(row['evidence_refs']) >= 2 and all(nonempty(row[k]) for k in
                ('title', 'recommendation', 'rationale', 'tradeoff')), row['id'] + ':reasoned-choice')
        require(errors, [r['order'] for r in model['next_gates']] == [1, 2, 3, 4], 'model:ordered-separate-gates')
        require(errors, [r['name'] for r in model['next_gates']] == ['Design approval', 'Bounded prototype',
            'Source and case review', 'Migration necessity and application'], 'model:gate-scope')
        for row in model['next_gates']:
            fields(errors, row, 'order name required permits does_not_permit', 'next-gate')
            require(errors, all(nonempty(row[k]) for k in ('required', 'permits', 'does_not_permit')), 'next-gate:boundaries')
        require(errors, model['deferred_gap_ids'] == [f'JI-G{i}' for i in range(1, 8)], 'model:seven-open-gaps')
        require(errors, nonempty(model['scope']) and 'not closure' in model['gap_disposition'], 'model:design-not-gap-closure')
        errors += validate_refs(model, 'model')
    except INPUT_ERRORS as exc:
        errors.append('model:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_examples(examples=None):
    errors = []
    try:
        e = read(HERE / 'worked-examples.json') if examples is None else examples
        proposals = read(RESEARCH / 'recommendations.json')
        sources = read(RESEARCH / 'sources.json')['observations']
        universes = read(RESEARCH / 'source-universes.json')
        gaps = read(RESEARCH / 'gaps.json')['gaps']
        fields(errors, e, 'document_type recorded_on status approval_actor applied base_catalogue boundaries retained_holds source_basis arrangements role_examples actual_assignments accepted_underlying_office_links government_membership_edges query_acceptance_examples negative_acceptance_cases counts gap_statuses', 'examples')
        require(errors, e['document_type'] == 'joint_arrangement_design_examples' and e['recorded_on'] == DATE, 'examples:document')
        require(errors, e['status'] == 'illustrative_design_only' and e['approval_actor'] is None and
                e['applied'] is False, 'examples:illustrative-not-approved')
        require(errors, e['base_catalogue'] == ref(PARENT / 'catalog.json', CATALOGUE_SHA), 'examples:base-catalogue')
        require(errors, exact(e['boundaries'], BOUNDARIES) and e['retained_holds'] == HOLDS, 'examples:boundaries-and-holds')
        require(errors, exact(e['counts'], COUNTS), 'examples:non-additive-counts')
        for key in ('actual_assignments', 'accepted_underlying_office_links', 'government_membership_edges'):
            require(errors, e[key] == [], 'examples:empty:' + key)
        require(errors, len(e['arrangements']) == 2, 'examples:two-arrangements')
        for i, row in enumerate(e['arrangements']):
            context = proposals['contexts'][i]
            fields(errors, row, 'id research_context_id label arrangement_kind status sovereign_jurisdiction_id catalogue_body_id canonical_entity_id identity_status legal_identity_status source_context_ref participant_scope evidence rule_edition_ref lifecycle_validity_inferred', 'arrangement')
            expected = dict(id=f'design-arrangement-{i+1}', research_context_id=context['id'], label=context['label'],
                arrangement_kind=context['kind'], status='illustrative_not_admitted', sovereign_jurisdiction_id=None,
                catalogue_body_id=None, canonical_entity_id=None, identity_status='provisional',
                legal_identity_status='not_assessed', source_context_ref=research_ref('recommendations.json', f'/contexts/{i}'),
                rule_edition_ref=research_ref('source-universes.json', f'/universes/{i}'), lifecycle_validity_inferred=False)
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'arrangement:' + str(i) + ':' + key)
            expected_scope = dict(government_scope_ids=context['participant_jurisdictions'],
                basis_kind=['analyst_mapping_of_office_classes', 'source_enumerated_contracting_governments_in_dated_edition'][i],
                basis=context['participant_scope_basis'], current_roster_claimed=False, government_identity_links=[],
                counting_unit='source_edition_scope_assertion_not_seats', national_denominator=False)
            require(errors, exact(row['participant_scope'], expected_scope), 'arrangement:source-scoped-participation:' + str(i))
            expected_evidence = [dict(source_id=s['id'], origin_ref=research_ref('sources.json', f'/observations/{j}'),
                locator=s['locator'], date_observations=s['date_observations'], source_updated_date=s['source_updated_date'],
                limits=s['limits']) for j, s in enumerate(sources) if s['id'] in context['source_ids']]
            require(errors, exact(row['evidence'], expected_evidence), 'arrangement:exact-source-observations:' + str(i))
        require(errors, len(e['role_examples']) == 4, 'examples:four-held-role-classes')
        rule_kinds = ['office_linked_rule', 'office_class_participation_rule', 'dependent_chair_rule', 'written_government_appointment_rule']
        for i, row in enumerate(e['role_examples']):
            source = proposals['proposals'][i]
            fields(errors, row, 'id decision_id source_label arrangement_ref role_capacity_kind record_layer source_selection_unit origin_ref occurrence_ref primary_source_ref locator underlying_office selection_rule overlap current_status valid_from valid_to numeric_capacity catalogue_position_id admission_status hold_id approval_actor applied', 'role')
            expected = dict(id=f'design-role-{i+1}', decision_id=source['id'], source_label=source['title'],
                arrangement_ref=f'design-arrangement-{i//2+1}', role_capacity_kind=['chair', 'member'][i%2],
                record_layer='role_class_observation', source_selection_unit='one_selected_role_class_fragment',
                origin_ref=research_ref('recommendations.json', f'/proposals/{i}'),
                occurrence_ref=research_ref('source-universes.json', f'/occurrences/{i}'),
                primary_source_ref=research_ref('sources.json', '/observations/' + str(0 if i < 2 else 2)),
                locator=source['locator'], current_status='not_assessed', valid_from=None, valid_to=None,
                numeric_capacity=None, catalogue_position_id=None, admission_status='held', hold_id=source['id'],
                approval_actor=None, applied=False)
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'role:' + source['id'] + ':' + key)
            occurrence = universes['occurrences'][i]
            require(errors, occurrence['proposal_id'] == source['id'] and occurrence['title'] == row['source_label']
                and occurrence['disposition'] == 'defer', 'role:held-source-occurrence')
            office = row['underlying_office']
            fields(errors, office, 'eligibility_expression candidate_references accepted_reference resolution_status', 'underlying-office')
            require(errors, nonempty(office['eligibility_expression']) and office['candidate_references'] == []
                and office['accepted_reference'] is None and office['resolution_status'] == 'not_reviewed', 'role:no-office-resolution')
            rule = row['selection_rule']
            fields(errors, rule, 'kind description depends_on_example dependency_kind actual_assignment_asserted qualifying_assignment_evidence', 'selection-rule')
            require(errors, rule['kind'] == rule_kinds[i], 'role:rule-kind:' + source['id'])
            require(errors, rule['depends_on_example'] == ('design-role-4' if i == 2 else None) and
                rule['dependency_kind'] == ('source_rule_dependency_not_actual_office_link' if i == 2 else None), 'role:chair-rule-dependency')
            require(errors, nonempty(rule['description']) and rule['actual_assignment_asserted'] is False
                and rule['qualifying_assignment_evidence'] == [], 'role:rule-not-assignment')
            overlap = row['overlap']
            fields(errors, overlap, 'may_overlap_other_capacity chair_excluded_from_membership independent_post_count qualification', 'overlap')
            require(errors, overlap['may_overlap_other_capacity'] is True and overlap['chair_excluded_from_membership'] is False
                and overlap['independent_post_count'] is None and nonempty(overlap['qualification']), 'role:non-additive-overlap')
        require(errors, [q['id'] for q in e['query_acceptance_examples']] == [f'Q{i}' for i in range(1, 7)], 'examples:six-query-requirements')
        for q in e['query_acceptance_examples']:
            fields(errors, q, 'id question expected example_ids counting_unit must_not_return', 'query-requirement')
            require(errors, all(nonempty(q[k]) for k in ('question', 'expected', 'counting_unit')) and
                len(q['must_not_return']) >= 2 and len(q['example_ids']) >= 1 and
                set(q['example_ids']) <= {f'design-role-{i}' for i in range(1, 5)}, 'query:bounded-output-contract')
        require(errors, [n['id'] for n in e['negative_acceptance_cases']] == [f'N{i}' for i in range(1, 17)], 'examples:sixteen-negative-requirements')
        for n in e['negative_acceptance_cases']:
            fields(errors, n, 'id mutation expected reason prototype_requirement', 'negative-requirement')
            require(errors, n['expected'] == 'reject_or_preserve_unknown' and n['prototype_requirement'] is True
                and nonempty(n['mutation']) and nonempty(n['reason']), 'negative:future-requirement-not-implemented-query')
        expected_gaps = [dict(id=g['id'], frozen_status=g['status'], closure_claimed=False,
            design_disposition='design_proposed_not_approved_or_closed' if i == 0 else 'retained_outside_this_design_resolution',
            origin_ref=research_ref('gaps.json', f'/gaps/{i}')) for i, g in enumerate(gaps)]
        require(errors, exact(e['gap_statuses'], expected_gaps), 'examples:seven-unclosed-gaps')
        errors += validate_refs(e, 'examples')
    except INPUT_ERRORS as exc:
        errors.append('examples:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def preservation(baseline=None, check_files=True):
    errors, counts = [], {}
    try:
        b = read(HERE / 'preservation-baseline.json') if baseline is None else baseline
        previous, receipt = read(PARENT / 'preservation-baseline.json'), read(PARENT / 'verification.json')
        fields(errors, b, 'recorded_on prior_package_files receipts canonical_files recorded_receipt_references_checked prior_receipt_errors navigation_before', 'preservation')
        require(errors, sha(PARENT / 'verification.json') == PARENT_RECEIPT_SHA, 'preservation:parent-receipt')
        parent_ref = dict(path=str((PARENT / 'verification.json').relative_to(ROOT)), sha256=PARENT_RECEIPT_SHA)
        expected = dict(prior_package_files=previous['prior_package_files'] +
            [dict(path=x['path'], sha256=x['sha256']) for x in receipt['files']] + [parent_ref],
            receipts=previous['receipts'] + [parent_ref], canonical_files=previous['canonical_files'])
        for key, rows in expected.items():
            require(errors, exact(sorted(b[key], key=lambda x:x['path']), sorted(rows, key=lambda x:x['path'])), 'preservation:closed-universe:' + key)
            require(errors, len(b[key]) == len({x['path'] for x in b[key]}), 'preservation:unique:' + key)
            counts[key] = len(b[key])
            for item in b[key]:
                fields(errors, item, 'path sha256', 'preservation-reference')
                if check_files:
                    require(errors, sha(safe(item['path'])) == item['sha256'], 'preservation:hash:' + item['path'])
        require(errors, counts == dict(prior_package_files=497, receipts=34, canonical_files=5), 'preservation:counts')
        require(errors, b['recorded_on'] == DATE and b['prior_receipt_errors'] == [] and
            b['recorded_receipt_references_checked'] == 463, 'preservation:recorded-checks')
        require(errors, b['navigation_before'] == receipt['navigation_after'], 'preservation:navigation-start')
        if check_files:
            # Only close inherited roots. Future sibling packages remain valid.
            inherited = {x['path'] for x in b['prior_package_files']}
            roots = {safe(x).relative_to(AREA).parts[0] for x in inherited}
            observed = {str(p.relative_to(ROOT)) for name in roots for p in (AREA / name).rglob('*')
                if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
            require(errors, observed == inherited, 'preservation:inherited-file-inventory')
            checked = 0
            for item in b['receipts']:
                for entry in read(safe(item['path']))['files']:
                    if entry['path'] != b['navigation_before']['path']:
                        require(errors, sha(safe(entry['path'])) == entry['sha256'], 'preservation:nested-reference:' + entry['path'])
                        checked += 1
            counts['receipt_file_references'] = checked
            require(errors, checked == 463, 'preservation:nested-count')
            require(errors, sha(PARENT / 'catalog.json') == CATALOGUE_SHA, 'preservation:catalogue')
    except INPUT_ERRORS as exc:
        errors.append('preservation:input:' + type(exc).__name__ + ':' + str(exc))
    return dict(ok=not errors, errors=errors, counts=counts)


def input_seals():
    errors = []
    require(errors, set(INPUT_HASHES) == set(INPUT_FILES), 'inputs:complete-seals-required')
    for name in INPUT_FILES:
        require(errors, sha(HERE / name) == INPUT_HASHES.get(name), 'input:file-seal:' + name)
    return errors


def parent_gate():
    spec = importlib.util.spec_from_file_location('joint_design_parent_batch23', PARENT / 'validate_batch.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate_release()


def summary():
    return dict(design_choices=8, conceptual_layers=4, illustrative_arrangements=2,
        held_role_class_examples=4, retained_holds=11, unclosed_gaps=7,
        query_acceptance_requirements=6, negative_acceptance_requirements=16,
        catalogue_descriptions=675, catalogue_contexts=279, catalogue_sources=686,
        coverage_cells_unchanged=480, new_catalogue_records=0, new_source_reads=0,
        accepted_office_links=0, actual_assignments=0, design_approved=False,
        typed_sidecar_implemented=False, catalogue_migration=False)


def validate_release(check_parent=True, check_seals=True):
    errors = validate_model() + validate_examples()
    preserved = preservation()
    errors += preserved['errors']
    checks = dict(preservation=preserved)
    if check_seals:
        errors += input_seals()
    if check_parent:
        parent = parent_gate()
        checks['parent_batch23'] = parent
        require(errors, parent['ok'], 'parent:batch23-full-gate')
    return dict(ok=not errors, errors=errors, checks=checks, summary=summary())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--semantic-only', action='store_true', help='Development checks only; no seals or parent release gate.')
    args = parser.parse_args()
    result = validate_release(check_parent=not args.semantic_only, check_seals=not args.semantic_only)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
