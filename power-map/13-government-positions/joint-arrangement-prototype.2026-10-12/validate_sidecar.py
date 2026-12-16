"""Read-only gates for a bounded joint-arrangement research prototype.

The fast data gate checks the closed fixture and claim-level invariants without
running the full historical release chain. Passing does not admit held cases.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
ROOT = HERE.parents[2]
DESIGN = AREA / 'joint-arrangement-design.2026-10-12'
RESEARCH = AREA / 'joint-inquiry-review.2026-10-12'
CATALOGUE = AREA / 'population-batch-23.2026-10-12/catalog.json'
DATE = '2026-10-12'
DESIGN_RECEIPT_SHA = '595b587eb7cb0cce5bd0399ab2863e06673ed05320c50467e8708f813d4b2548'
CATALOGUE_SHA = '6ea46a420ce50cc34bf6858051460bc457f8323d86189182b7dcdff3f60c1ba8'
DESIGN_HASHES = {
    'model-proposal.json': '78f2d1144c36c01a52a0f54e0f738dd503a5aeaf067f9c41f2be74fd6ffb062c',
    'worked-examples.json': 'c233ce79f8316511d6b862dd30302e8d6253b902ce2b147dfe160d662b193341',
}
RESEARCH_HASHES = {
    'recommendations.json': 'ba07c3d1da1edfdad83e7b43ee0fce045b9df8274a2989b033aed47fdf464263',
    'sources.json': '29cc7ce0d2cadd7d33c830640dfad75d3d90a6e92ccd1385aa509d23bd9be55c',
    'source-universes.json': 'a4f19b7c9a3e12f3dc280406725d97239446c893f0f155f5441fe4950172379a',
    'gaps.json': 'c5c0f17e7027aacc3fa852ecc9d6d6168d0f88037c704f1fc8d6ea77f679bca2',
}
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652',
         'JI1', 'JI2', 'JI3', 'JI4']
INPUT_FILES = ('schema.json', 'sidecar.json', 'assemble_sidecar.py',
               'approval.json', 'application-ledger.json', 'preservation-baseline.json')
# Filled only after the final independent data and scope audit.
INPUT_HASHES = {
    "schema.json": "226b3011d0d196dce329d7dd2f5ca51f351ac3f1326aed5b7e51aa7bec2dd3ac",
    "sidecar.json": "5831b046c8360f7bd4946a86af8be2fab0f808c255fc557cdbd706f0cdb24561",
    "assemble_sidecar.py": "7ead540b8ed2e9124a9ffa12946b935d580c1a2b889629517783512f354d96af",
    "approval.json": "724f6ad8282105180f7c4a68fa247a4c6e1b5b26dadb808d6cb5319b940208e4",
    "application-ledger.json": "63429ca74bffd718a3a82edd829e944b9de7e4b58cf6c98db46d004215e11f7f",
    "preservation-baseline.json": "18d04dca4123a23389caa626ff5f2faf98f9668107f58f5e7339fafe720582c8"
}
INPUT_ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, SchemaError)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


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


def design_ref(name, where=''):
    return ref(DESIGN / name, DESIGN_HASHES[name], where)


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


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frozen_inputs():
    errors = []
    for directory, hashes in ((DESIGN, DESIGN_HASHES), (RESEARCH, RESEARCH_HASHES)):
        for name, digest in hashes.items():
            require(errors, sha(directory / name) == digest, 'frozen:' + directory.name + '/' + name)
    require(errors, sha(DESIGN / 'verification.json') == DESIGN_RECEIPT_SHA, 'frozen:design-receipt')
    require(errors, sha(CATALOGUE) == CATALOGUE_SHA, 'frozen:catalogue')
    return errors


def preservation(baseline=None, check_files=True):
    errors, counts = [], {}
    try:
        b = read(HERE / 'preservation-baseline.json') if baseline is None else baseline
        previous, receipt = read(DESIGN / 'preservation-baseline.json'), read(DESIGN / 'verification.json')
        fields(errors, b, 'recorded_on prior_package_files receipts canonical_files recorded_receipt_references_checked prior_receipt_errors navigation_before', 'preservation')
        require(errors, sha(DESIGN / 'verification.json') == DESIGN_RECEIPT_SHA, 'preservation:design-receipt')
        parent_ref = dict(path=str((DESIGN / 'verification.json').relative_to(ROOT)), sha256=DESIGN_RECEIPT_SHA)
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
        require(errors, counts == dict(prior_package_files=504, receipts=35, canonical_files=5), 'preservation:counts')
        require(errors, b['recorded_on'] == DATE and b['prior_receipt_errors'] == [] and
            b['recorded_receipt_references_checked'] == 469, 'preservation:recorded-checks')
        require(errors, b['navigation_before'] == receipt['navigation_after'], 'preservation:navigation-start')
        if check_files:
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
            require(errors, checked == 469, 'preservation:nested-count')
            require(errors, sha(CATALOGUE) == CATALOGUE_SHA, 'preservation:catalogue')
            catalogue = read(CATALOGUE)
            require(errors, len(catalogue['positions']) == 675 and len(catalogue['bodies']) == 279
                and len(catalogue['sources']) == 686 and len(catalogue['coverage']) == 480, 'preservation:catalogue-counts')
    except INPUT_ERRORS as exc:
        errors.append('preservation:input:' + type(exc).__name__ + ':' + str(exc))
    return dict(ok=not errors, errors=errors, counts=counts)


def input_seals():
    errors = []
    require(errors, set(INPUT_HASHES) == set(INPUT_FILES), 'inputs:complete-seals-required')
    for name in INPUT_FILES:
        try:
            require(errors, sha(HERE / name) == INPUT_HASHES.get(name), 'input:file-seal:' + name)
        except INPUT_ERRORS as exc:
            errors.append('input:unreadable:' + name + ':' + type(exc).__name__)
    return errors


def parent_gate():
    return load_module('joint_prototype_parent_design', DESIGN / 'validate_design.py').validate_release()


APPROVAL_BOUNDARIES = dict(new_local_sidecar_schema=True, typed_prototype_implemented=True,
    read_only_query_interface=True, existing_catalogue_schema_changed=False,
    catalogue_changed=False, catalogue_descriptions=675, catalogue_contexts=279,
    catalogue_sources=686, coverage_cells_changed=0, canonical_changed=False,
    new_catalogue_position_ids=[], new_catalogue_body_ids=[], new_jurisdiction_nodes=0,
    case_admissions_approved=[], accepted_underlying_office_links=0,
    actual_assignments_asserted=0, government_membership_edges_added=0,
    authority_edges_added=0, identity_cases_decided=0, aliases_approved=[],
    holders_included=False, current_law_certified=False, new_source_reads_claimed=0,
    new_retrievals_claimed=0, database_writes=False, outreach='prohibited',
    mcp_deployment=False, holds_released=[], future_migration_authorized=False)
COUNTS = dict(arrangement_descriptions=2, participant_scope_assertions=2,
    office_eligibility_descriptions=4, held_role_class_descriptions=4,
    selection_rule_descriptions=4, selected_occurrences_reused=4,
    source_observations_reused=4, source_universes_reused=2,
    actual_assignments=0, accepted_office_links=0, new_catalogue_records=0,
    new_coverage_cells=0, independently_occupied_posts=None, additive_grand_total=None)


def validate_application(approval=None, ledger=None, check_files=True):
    errors = []
    try:
        a = read(HERE / 'approval.json') if approval is None else approval
        ledger = read(HERE / 'application-ledger.json') if ledger is None else ledger
        model = read(DESIGN / 'model-proposal.json')
        fields(errors, a, 'document_type recorded_on approval_actor recommendation_actor user_instruction approved_design approved_design_decisions implementation_authorized implementation_scope continued_case_holds retained_holds boundaries limits', 'approval')
        require(errors, a['document_type'] == 'joint_arrangement_prototype_approval' and a['recorded_on'] == DATE,
            'approval:document')
        require(errors, a['approval_actor'] == 'user' and exact(a['recommendation_actor'],
            dict(kind='assistant', role='P', human_review_claimed=False)), 'approval:actor-separation')
        require(errors, a['user_instruction'] == "JM1-JM8 approved. Let's do the next step", 'approval:literal-user-instruction')
        require(errors, a['approved_design'] == design_ref('model-proposal.json') and
            a['approved_design_decisions'] == [f'JM{i}' for i in range(1, 9)], 'approval:eight-frozen-design-choices')
        require(errors, a['implementation_authorized'] is True and nonempty(a['implementation_scope'])
            and nonempty(a['limits']), 'approval:explicit-bounded-implementation')
        require(errors, a['continued_case_holds'] == [f'JI{i}' for i in range(1, 5)] and
            a['retained_holds'] == HOLDS and exact(a['boundaries'], APPROVAL_BOUNDARIES), 'approval:no-case-admission')
        fields(errors, ledger, 'document_type recorded_on status recommendation_actor approval_actor approval_ref decisions case_dispositions retained_holds boundaries frozen_design_unchanged limits', 'ledger')
        require(errors, ledger['document_type'] == 'joint_arrangement_design_implementation_ledger'
            and ledger['recorded_on'] == DATE and ledger['status'] == 'approved_design_implemented_as_bounded_local_prototype',
            'ledger:document')
        require(errors, ledger['approval_actor'] == 'user' and ledger['recommendation_actor'] == a['recommendation_actor']
            and ledger['approval_ref'] == 'approval.json', 'ledger:approval-provenance')
        require(errors, ledger['retained_holds'] == HOLDS and exact(ledger['boundaries'], APPROVAL_BOUNDARIES)
            and ledger['frozen_design_unchanged'] is True and nonempty(ledger['limits']), 'ledger:boundaries')
        require(errors, [r['decision_id'] for r in ledger['decisions']] == [f'JM{i}' for i in range(1, 9)],
            'ledger:eight-design-implementations')
        for index, row in enumerate(ledger['decisions']):
            fields(errors, row, 'decision_id design_ref approved_design_title accepted_recommendation approved_by design_choice_implemented implementation_scope implementation_artifacts case_admission_authorized', 'ledger:decision')
            proposal = model['decisions'][index]
            require(errors, row['decision_id'] == proposal['id'] and row['approved_design_title'] == proposal['title']
                and row['accepted_recommendation'] == proposal['recommendation']
                and row['design_ref'] == design_ref('model-proposal.json', f'/decisions/{index}'), 'ledger:frozen-choice:' + str(index))
            require(errors, row['approved_by'] == 'user' and row['design_choice_implemented'] is True
                and row['case_admission_authorized'] is False and nonempty(row['implementation_scope']), 'ledger:implementation-not-admission')
            names = row['implementation_artifacts']
            require(errors, len(names) >= 2 and len(names) == len(set(names)), 'ledger:artifacts')
            for name in names:
                require(errors, name in {'schema.json', 'assemble_sidecar.py', 'sidecar.json', 'query.py',
                    'validate_sidecar.py', 'test_sidecar.py', 'test_query.py', 'approval.json', 'application-ledger.json'}, 'ledger:artifact-allowlist')
                if check_files:
                    require(errors, (HERE / name).is_file(), 'ledger:artifact-exists:' + name)
        require(errors, exact(ledger['case_dispositions'], [dict(case_id=f'JI{i}',
            disposition='approved_admission_hold_retained', catalogue_record_created=False,
            accepted_office_link_created=False, actual_assignment_asserted=False) for i in range(1, 5)]),
            'ledger:four-continued-case-holds')
        errors += validate_refs([a, ledger], 'application')
    except INPUT_ERRORS as exc:
        errors.append('application:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_data(data=None, check_seals=True):
    """Fast fail-closed validation, with no parent-chain or preservation scan.

    check_seals=False is for explicit development checks only. Consumers use the
    default; schema/assembler integrity then cannot be bypassed by relaxed files.
    """
    errors = []
    try:
        if check_seals:
            names = ('schema.json', 'assemble_sidecar.py', 'approval.json', 'application-ledger.json') + (('sidecar.json',) if data is None else ())
            for name in names:
                require(errors, sha(HERE / name) == INPUT_HASHES.get(name), 'input:file-seal:' + name)
            if errors:
                return errors
        errors += frozen_inputs()
        if errors:
            return errors
        data = read(HERE / 'sidecar.json') if data is None else data
        schema = read(HERE / 'schema.json')
        def local_refs(value):
            if isinstance(value, list):
                return all(local_refs(x) for x in value)
            if isinstance(value, dict):
                return all(isinstance(v, str) and v.startswith('#/') for k, v in value.items()
                    if k in ('$ref', '$dynamicRef')) and all(local_refs(x) for x in value.values())
            return True
        require(errors, local_refs(schema), 'schema:local-references-only')
        if errors:
            return errors
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        errors += ['schema:' + '/'.join(map(str, e.absolute_path)) + ':' + e.message
            for e in sorted(validator.iter_errors(data), key=lambda e:str(list(e.absolute_path)))]
        if errors:
            return errors
        examples = read(DESIGN / 'worked-examples.json')
        proposals = read(RESEARCH / 'recommendations.json')
        source_rows = read(RESEARCH / 'sources.json')['observations']
        universe_document = read(RESEARCH / 'source-universes.json')
        universes = universe_document['universes']
        require(errors, data['document_type'] == 'joint_arrangement_research_sidecar' and
            data['prototype_version'] == '0.1.0' and data['recorded_on'] == DATE and
            data['status'] == 'prototype_fixture_not_catalogue_admitted', 'data:bounded-prototype')
        require(errors, data['provenance'] == dict(design_proposal=design_ref('model-proposal.json'),
            worked_examples=design_ref('worked-examples.json'), source_observations=research_ref('sources.json'),
            source_universes=research_ref('source-universes.json'), base_catalogue=ref(CATALOGUE, CATALOGUE_SHA)), 'data:frozen-provenance')
        require(errors, data['retained_holds'] == HOLDS, 'data:eleven-retained-holds')
        expected_boundaries = dict(examples['boundaries'])
        del expected_boundaries['schema_changed']
        expected_boundaries.update(existing_catalogue_schema_changed=False, new_local_sidecar_schema=True)
        require(errors, exact(data['boundaries'], expected_boundaries), 'data:boundaries')
        require(errors, exact(data['counts'], COUNTS), 'data:non-additive-counts')
        for key in ('actual_assignments', 'accepted_underlying_office_links', 'government_membership_edges'):
            require(errors, data[key] == [], 'data:empty:' + key)
        specifications = [('arrangements', 'ja-arrangement-', 2), ('participant_scopes', 'ja-scope-', 2),
            ('office_eligibilities', 'ja-office-', 4), ('role_capacities', 'ja-role-', 4), ('selection_rules', 'ja-rule-', 4)]
        for key, prefix, size in specifications:
            require(errors, [x['id'] for x in data[key]] == [prefix + str(i) for i in range(1, size+1)], 'data:closed-ids:' + key)
        require(errors, [x['id'] for x in data['sources']] == ['ji-s01', 'ji-s02', 'ji-s03', 'ji-s08'], 'data:four-reused-observations')
        for row, source_index in zip(data['sources'], (0, 1, 2, 7)):
            require(errors, row == dict(source_rows[source_index],
                origin_ref=research_ref('sources.json', f'/observations/{source_index}')), 'source:exact-frozen-observation:' + row['id'])
        require(errors, data['source_universes'] == [dict(universes[i],
            origin_ref=research_ref('source-universes.json', f'/universes/{i}')) for i in range(2)], 'data:two-unchanged-extraction-universes')
        for index, arrangement in enumerate(data['arrangements']):
            original = examples['arrangements'][index]
            context = proposals['contexts'][index]
            for key in ('research_context_id', 'label', 'arrangement_kind', 'sovereign_jurisdiction_id',
                'catalogue_body_id', 'canonical_entity_id', 'identity_status', 'legal_identity_status',
                'source_context_ref', 'evidence', 'rule_edition_ref', 'lifecycle_validity_inferred'):
                require(errors, exact(arrangement[key], original[key]), 'arrangement:frozen-claim:' + str(index) + ':' + key)
            require(errors, arrangement['research_context_id'] == context['id'] and
                arrangement['source_universe_id'] == universes[index]['id'] and
                arrangement['origin_ref'] == design_ref('worked-examples.json', f'/arrangements/{index}'), 'arrangement:context-lineage')
            scope = data['participant_scopes'][index]
            for key, value in original['participant_scope'].items():
                require(errors, exact(scope[key], value), 'scope:frozen-claim:' + str(index) + ':' + key)
            require(errors, scope['government_scope_ids'] == context['participant_jurisdictions'] and
                scope['arrangement_ref'] == arrangement['id'] and scope['source_universe_id'] == arrangement['source_universe_id']
                and scope['source_universe_relation'] == 'context_association_not_participant_enumeration'
                and scope['origin_ref'] == design_ref('worked-examples.json', f'/arrangements/{index}/participant_scope'),
                'scope:not-roster-or-title-universe-expansion')
            scope_evidence = dict(source_id=('ji-s01', 'ji-s03')[index], source_universe_id=universes[index]['id'],
                origin_ref=research_ref('sources.json', f'/observations/{(0, 2)[index]}'),
                locator=('Paragraph 1: first-minister office classes mapped to home-government scope',
                    'Schedule 1 opening parties: contracting-government scope in the inspected compilation')[index])
            require(errors, scope['evidence'] == scope_evidence, 'scope:claim-specific-control-locator')
        for index, role in enumerate(data['role_capacities']):
            original, proposal = examples['role_examples'][index], proposals['proposals'][index]
            office, rule = data['office_eligibilities'][index], data['selection_rules'][index]
            context_index = index // 2
            arrangement = data['arrangements'][context_index]
            universe = universes[context_index]
            evidence = dict(source_id=('ji-s01', 'ji-s03')[context_index], source_universe_id=universe['id'],
                origin_ref=research_ref('sources.json', f'/observations/{(0, 2)[context_index]}'), locator=proposal['locator'])
            for key in ('decision_id', 'source_label', 'role_capacity_kind', 'record_layer', 'source_selection_unit',
                'origin_ref', 'occurrence_ref', 'primary_source_ref', 'locator', 'overlap', 'current_status',
                'valid_from', 'valid_to', 'numeric_capacity', 'catalogue_position_id', 'admission_status', 'hold_id'):
                require(errors, exact(role[key], original[key]), 'role:frozen-claim:' + str(index) + ':' + key)
            require(errors, role['decision_id'] == proposal['id'] and role['source_label'] == proposal['title']
                and role['hold_id'] == proposal['id'] and universe_document['occurrences'][index]['proposal_id'] == proposal['id']
                and universe_document['occurrences'][index]['disposition'] == 'defer', 'role:held-occurrence-lineage')
            require(errors, role['admission_approval_actor'] is None and role['case_admitted'] is False
                and role['design_example_ref'] == design_ref('worked-examples.json', f'/role_examples/{index}'), 'role:design-not-admission')
            require(errors, role['office_eligibility_ref'] == office['id'] and role['selection_rule_ref'] == rule['id']
                and rule['office_eligibility_ref'] == office['id'], 'role:exact-layer-joins')
            for row in (role, office, rule):
                require(errors, row['arrangement_ref'] == arrangement['id'] and row['decision_id'] == proposal['id']
                    and row['evidence'] == evidence, 'role:shared-context-and-claim-evidence')
            for row in (role, rule):
                require(errors, row['source_universe_id'] == universe['id'], 'role:source-universe-fk')
            for key, value in original['underlying_office'].items():
                require(errors, exact(office[key], value), 'office:frozen-unresolved-eligibility:' + str(index) + ':' + key)
            require(errors, office['origin_ref'] == design_ref('worked-examples.json', f'/role_examples/{index}/underlying_office')
                and office['record_layer'] == 'office_eligibility_description_not_new_office', 'office:lineage-not-new-position')
            for key in ('kind', 'description', 'dependency_kind', 'actual_assignment_asserted', 'qualifying_assignment_evidence'):
                require(errors, exact(rule[key], original['selection_rule'][key]), 'rule:frozen-claim:' + str(index) + ':' + key)
            require(errors, rule['depends_on_rule'] == ('ja-rule-4' if index == 2 else None), 'rule:chair-dependency-not-portfolio-link')
            require(errors, rule['origin_ref'] == design_ref('worked-examples.json', f'/role_examples/{index}/selection_rule')
                and rule['rule_effect_status'] == 'not_assessed' and rule['rule_effect_from'] is None and rule['rule_effect_to'] is None,
                'rule:no-inferred-effectivity')
        errors += validate_refs(data, 'sidecar')
        expected = load_module('joint_prototype_assembler', HERE / 'assemble_sidecar.py').build()
        require(errors, exact(data, expected), 'data:deterministic-reproduction')
    except INPUT_ERRORS as exc:
        errors.append('data:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def summary():
    return dict(approved_design_choices=8, typed_sidecar_implemented=True,
        read_only_query_implemented=True, arrangement_descriptions=2,
        participant_scope_assertions=2, office_eligibility_descriptions=4,
        held_role_class_descriptions=4, selection_rule_descriptions=4,
        source_observations_reused=4, source_universes_reused=2,
        actual_assignments=0, accepted_office_links=0, retained_holds=11,
        catalogue_descriptions=675, catalogue_contexts=279, catalogue_sources=686,
        coverage_cells_unchanged=480, new_catalogue_records=0, new_source_reads=0,
        catalogue_migration=False, holds_released=[])


def validate_release(check_parent=True, check_seals=True):
    errors = validate_data(check_seals=check_seals) + validate_application()
    preserved = preservation()
    errors += preserved['errors']
    checks = dict(preservation=preserved)
    if check_seals:
        errors += input_seals()
    if check_parent:
        parent = parent_gate()
        checks['parent_design'] = parent
        require(errors, parent['ok'], 'parent:design-full-gate')
    return dict(ok=not errors, errors=errors, checks=checks, summary=summary())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--semantic-only', action='store_true', help='Development checks only; skip input seals and historical release cascade.')
    args = parser.parse_args()
    result = validate_release(check_parent=not args.semantic_only, check_seals=not args.semantic_only)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
