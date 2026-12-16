"""Validate batch seventeen and the actual frozen parent chain, without writes.

House descriptions are a typed derived sidecar, not admitted catalogue offices.
The catalogue uses the unchanged parent schema by explicit reference. Historical
selection indexes are inherited at their frozen paths rather than copied again.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from collections import Counter
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'population-batch-16.2026-10-07'
IMPLEMENTATION = HERE.parent / 'identity-implementation.2026-10-07'
CORE = HERE.parent / 'spine.v0.1.0'
ROOT = HERE.parents[2]
PARENT_INDEXES = ('schema.json', 'body-universe.json', 'jurisdiction-sample.json',
    'integrity-sample.json', 'court-sample.json', 'specialist-sample.json', 'service-sample.json',
    'local-sample.json', 'rural-sample.json', 'frontline-sample.json',
    'school-leadership-sample.json', 'clinical-operational-sample.json',
    'source-temporality.json', 'ministry-universe.json', 'committee-sample.json',
    'context-scope.json', 'applicability-observations.json', 'identity-review.json')
IMPLEMENTATION_INPUTS = ('approval.json', 'preservation-baseline.json', 'temporal-schema.json',
    'continuity-schema.json', 'retrieval-clarifications.json', 'temporal-claims.json',
    'continuity-proposals.json', 'validate_models.py', 'validate_implementation.py')
RESEARCH_INPUTS = ('shadow-research.json', 'shadow-overlay.json', 'house-contexts.json',
                   'house-context-schema.json', 'house-research.json')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def validate_catalog(catalog=None, *, check_parent=True):
    errors = []
    try:
        c = read(HERE / 'catalog.json') if catalog is None else catalog
        p = read(PARENT / 'catalog.json')
        overlay = read(HERE / 'shadow-overlay.json')
        schema = read(PARENT / 'schema.json')
        Draft202012Validator.check_schema(schema)
        errors.extend('schema:' + '/'.join(map(str,e.absolute_path)) + ':' + e.message
                      for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(c))
        if errors:
            return errors
        extended = {'positions', 'bodies', 'sources', 'role_types'}
        for key in p:
            if key in extended:
                if not exact(c[key][:len(p[key])], p[key]):
                    errors.append('inheritance:' + key)
                if not exact(c[key][len(p[key]):], overlay[key]):
                    errors.append('additions:' + key)
            elif key != 'coverage' and not exact(c[key], p[key]):
                errors.append('inheritance:' + key)
        for old, new in zip(p['coverage'], c['coverage']):
            is_target = old['jurisdiction_id'] == 'AU' and old['domain'] == 'legislature'
            if not is_target and not exact(old, new):
                errors.append('coverage:unrelated-cell-changed')
            if is_target:
                for key in old.keys() - {'source_ids','record_ids'}:
                    if not exact(old[key], new[key]): errors.append('coverage:status-or-action-changed')
                expected_ids = old['record_ids'] + [r['id'] for r in overlay['positions']]
                expected_sources = list(dict.fromkeys(old['source_ids'] + [e['source_id']
                    for r in overlay['positions'] for e in r['evidence']]))
                if new['record_ids'] != expected_ids or new['source_ids'] != expected_sources:
                    errors.append('coverage:exact-append-required')
        if len(c['coverage']) != 480:
            errors.append('coverage:480-cells')
        additions = c['positions'][len(p['positions']):]
        if len(additions) != 42 or [x['id'] for x in additions] != [f'gpo-{i:04d}' for i in range(588,630)]:
            errors.append('shadow:42-position-ids')
        for position in additions:
            if position['body_id'] != 'gpb-0269' or position['role_type_ids'] != ['shadow_minister'] or position['function_facets'] != ['parliamentary']:
                errors.append('shadow:parliamentary-not-executive')
            if any(position[k] is not None for k in ('valid_from','valid_to','capacity','canonical_entity_id')):
                errors.append('shadow:no-validity-capacity-canonical-inference')
            if position['current_status'] != 'not_assessed' or position['vacancy_status'] != 'not_assessed' or position['review_status'] != 'unreviewed':
                errors.append('shadow:unreviewed-not-current-roster')
            if 'Shadow' not in position['title']:
                errors.append('shadow:qualifier-required')
        if len(c['role_types']) != 215 or len(c['bodies']) != 269:
            errors.append('counts:template-and-context')
        if next(x for x in c['positions'] if x['id'] == 'gpo-0005') != next(x for x in p['positions'] if x['id'] == 'gpo-0005'):
            errors.append('house:aggregate-changed')
        assembled = module('b17_assembler', HERE / 'assemble_batch.py').build()
        if not exact(c, assembled): errors.append('reproduction:catalogue')
        if errors:
            return errors
        if check_parent:
            parent = module('b17_actual_parent', PARENT / 'validate_batch.py')
            errors += ['parent16:' + e for e in parent.validate_bundle(parent.load_bundle())]
        # Only after real parent/PDF provenance validation, use the original
        # generic semantic checker on an ephemeral compatibility projection.
        # Neither the saved catalogue nor any PDF observation is reclassified.
        projected = copy.deepcopy(c)
        projected['schema_version'] = '0.1.0'
        for source in projected['sources']:
            if source['access_state'] == 'pdf_read': source['access_state'] = 'html_read'
        core = module('b17_core', CORE / 'validate.py')
        errors += core.validate_catalog(projected, read(CORE / 'schema.json'))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration) as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def summary():
    c = read(HERE / 'catalog.json')
    return {'descriptions': len(c['positions']),
            'identifiable_descriptions': sum(p['record_kind']=='identifiable_position' for p in c['positions']),
            'pools': sum(p['record_kind']=='position_pool' for p in c['positions']),
            'role_templates': len(c['role_types']), 'contexts': len(c['bodies']),
            'sources': len(c['sources']), 'sources_by_access': dict(Counter(s['access_state'] for s in c['sources'])),
            'coverage': dict(Counter(s['status'] for s in c['coverage'])),
            'derived_house_descriptions_in_sidecar': 150, 'house_catalogue_additions': 0,
            'holders': 0, 'identity_cases_approved': 0, 'canonical_import': False}


def dependency_paths():
    return ([PARENT / name for name in (*PARENT_INDEXES, 'catalog.json', 'verification.json', 'validate_batch.py')]
            + [IMPLEMENTATION / name for name in IMPLEMENTATION_INPUTS]
            + [HERE / name for name in RESEARCH_INPUTS])


def validate_manifest(value=None):
    errors = []
    try:
        m = read(HERE / 'batch-manifest.json') if value is None else value
        expected_paths = {str(p.relative_to(ROOT)) for p in dependency_paths()}
        declared_paths = [r['path'] for r in m['dependencies']]
        if len(declared_paths) != len(expected_paths) or set(declared_paths) != expected_paths:
            errors.append('manifest:exact-dependency-set')
        for item in m['dependencies']:
            path = (ROOT / item['path']).resolve()
            if not path.is_relative_to(ROOT):
                errors.append('manifest:outside-path')
            elif hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
                errors.append('manifest:hash:' + item['path'])
        if not exact(m['counts'], summary()): errors.append('manifest:counts')
        if m['added_position_ids'] != [f'gpo-{i:04d}' for i in range(588,630)]:
            errors.append('manifest:position-ids')
        if m['added_role_type_ids'] != ['shadow_minister'] or m['added_body_ids'] != ['gpb-0269']:
            errors.append('manifest:template-context')
        if not exact(m['boundaries'], {'holders_included':False,'canonical_import_authorized':False,
            'individual_identity_decisions':0,'old_files_rewritten':False,'database_writes':False,
            'outreach':'prohibited','mcp_deployed':False}):
            errors.append('manifest:scope-boundaries')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append('manifest:input:' + str(exc))
    return errors


def validate_release(catalog=None):
    """Default release gate covers all sidecars, approval, parent and registers."""
    errors = validate_catalog(catalog)
    results = {}
    for label, path, function in (
        ('implementation', IMPLEMENTATION / 'validate_implementation.py', 'validate'),
        ('shadow', HERE / 'validate_shadow.py', 'validate'),
        ('house', HERE / 'validate_house.py', 'validate')):
        try:
            result = getattr(module('b17_release_' + label, path), function)()
            results[label] = result
            if result.get('ok') is False or result.get('status') not in (None, 'pass', 'passed'):
                errors.append(label + ':' + str(result))
        except Exception as exc:
            errors.append(label + ':' + str(exc))
    errors += validate_manifest()
    try:
        documents = module('b17_registers', HERE / 'render_documents.py').build()
        for name, value in documents.items():
            if (HERE/name).read_text(encoding='utf-8') != value:
                errors.append('register:stale:' + name)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append('register:input:' + str(exc))
    return {'ok': not errors, 'errors': errors, 'checks': results,
            'summary': summary() if not errors else None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=HERE / 'catalog.json')
    args = parser.parse_args()
    result = validate_release(read(args.catalog))
    print(json.dumps(result,indent=2))
    raise SystemExit(not result['ok'])
