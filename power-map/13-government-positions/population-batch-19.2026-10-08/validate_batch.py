"""Read-only gate for user-approved R1–R9 and continuing R10–R11 holds.

Description acceptance is deliberately separate from identity, legal authority,
currentness and canonical approval. Historical research remains immutable.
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
PARENT = AREA / 'population-batch-18.2026-10-07'
RESEARCH = AREA / 'deferred-role-review.2026-10-07'
SCHEMA_PATH = AREA / 'population-batch-16.2026-10-07/schema.json'
CORE = AREA / 'spine.v0.1.0'
PARENT_SHA = '3a6fcc161f339c097dea9eab8488371547fab2acca76eb43612d8eea90655bd8'
SCHEMA_SHA = '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'
RECOMMENDATIONS_SHA = 'c49c6554bb5cb6c4b1b7c7defcbfa5c9067234ae9268fcd662d47bcaa3e241f9'
SOURCES_SHA = '6b97d9e990022e2baf892876a27fa5f0c73a6222da6578aaf5e4f13098e5aaf9'
READ_DATE = '2026-10-07'
APPROVAL_DATE = '2026-10-08'
ADMITTED = [f'R{i}' for i in range(1, 10)]
HOLDS = ['R10', 'R11']
SOURCE_IDS = ['dr-s01', 'dr-s02', 'dr-s04', 'dr-s05', 'dr-s06', 'dr-s07',
              'dr-s08', 'dr-s09', 'dr-s10', 'dr-s14', 'dr-s15']
LABEL_SOURCES = [['dr-s01'], ['dr-s01', 'dr-s06'], ['dr-s01', 'dr-s06'],
                 ['dr-s01', 'dr-s06'], ['dr-s01'], ['dr-s01'],
                 ['dr-s07', 'dr-s14'], ['dr-s08', 'dr-s14'], ['dr-s10', 'dr-s14']]
PMC_LOCATORS = [
    'Title column, Prime Minister and Cabinet portfolio, data row 3: Vice-President parenthesis; headers excluded.',
    'Title column, Prime Minister and Cabinet portfolio, data row 3: Manager of Government Business parenthesis; headers excluded.',
    'Title column, Foreign Affairs and Trade portfolio, data row 1: Leader of the Government parenthesis; headers excluded.',
    'Title column, Foreign Affairs and Trade portfolio, data row 2: Deputy Leader of the Government parenthesis; headers excluded.',
    'Title column, Home Affairs portfolio, data row 3: Leader of the House parenthesis; headers excluded.',
    'Title column, Health, Disability and Ageing portfolio, data row 2: Deputy Leader of the House parenthesis; headers excluded.',
]
TARGETS = [
    ('R1', 'gpo-0634', 'Vice-President of the Executive Council', 'gpb-0270', 'executive_council_vice_president'),
    ('R2', 'gpo-0635', 'Manager of Government Business in the Senate', 'gpb-0003', 'house_leader'),
    ('R3', 'gpo-0636', 'Leader of the Government in the Senate', 'gpb-0003', 'house_leader'),
    ('R4', 'gpo-0637', 'Deputy Leader of the Government in the Senate', 'gpb-0003', 'deputy_house_leader'),
    ('R5', 'gpo-0638', 'Leader of the House', 'gpb-0004', 'house_leader'),
    ('R6', 'gpo-0639', 'Deputy Leader of the House', 'gpb-0004', 'deputy_house_leader'),
    ('R7', 'gpo-0640', 'Shadow Minister for Defence Industry', 'gpb-0269', 'shadow_minister'),
    ('R8', 'gpo-0641', 'Shadow Minister for Defence Personnel', 'gpb-0269', 'shadow_minister'),
    ('R9', 'gpo-0642', 'Shadow Minister for Choice in Childcare and Early Learning', 'gpb-0269', 'shadow_minister'),
]
INPUT_HASHES = {
    'approval.json': '80c1975bd63741def61fec0a67ab4a6fc78f2d70d56fc3c83d5a0639257c9a6b',
    'preservation-baseline.json': 'ff7d17a83283ec184a036885bfe022fc27cf555383b39a02c79c05ec5831518b',
    'additions.json': '908b980a9fa6e5f687a587a99fb7c5ddc66da321926d3bb1a2975882459e0c10',
    'source-adapters.json': 'b6d94340a42ff9c4e3d3fee23d950c92af75158e0e9bf2a27a0236bfc636e303',
    'application-ledger.json': '473309b6c2725127d3d5db17a56e293830e045078160afa86357816203b6c69c',
}
INPUT_FILES = ('approval.json', 'preservation-baseline.json', 'additions.json',
               'source-adapters.json', 'application-ledger.json')
RESEARCH_FILES = ('recommendations.json', 'sources.json', 'preservation-baseline.json',
                  'validate_research.py', 'test_research.py', 'README.md', 'verification.json')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def safe(value):
    p = (ROOT / value).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError('out-of-repository dependency')
    return p


def supplied(value, filename):
    return read(HERE / filename) if value is None else value


def input_seals(inputs):
    errors = []
    if set(INPUT_HASHES) != set(INPUT_FILES):
        errors.append('inputs:complete-seals-required')
    for filename in INPUT_FILES:
        if sha(HERE / filename) != INPUT_HASHES.get(filename):
            errors.append('input:file-seal:' + filename)
        if not exact(inputs[filename], read(HERE / filename)):
            errors.append('input:supplied-object-seal:' + filename)
    return errors


def preservation(baseline=None, check_files=True):
    errors = []
    counts = {'receipts': 0, 'package_files': 0, 'canonical_files': 0}
    try:
        base = supplied(baseline, 'preservation-baseline.json')
        old = read(RESEARCH / 'preservation-baseline.json')
        if check_files and (sha(HERE / 'preservation-baseline.json') != INPUT_HASHES.get('preservation-baseline.json')
                            or not exact(base, read(HERE / 'preservation-baseline.json'))):
            errors.append('preservation:baseline-seal')
        expected_receipts = old['receipts'] + [{
            'path': str((RESEARCH / 'verification.json').relative_to(ROOT)),
            'sha256': sha(RESEARCH / 'verification.json'), 'files_checked': 6}]
        actual = [{k: r[k] for k in ('path', 'sha256', 'files_checked')} for r in base['receipts']]
        expected = [{k: r[k] for k in ('path', 'sha256', 'files_checked')} for r in expected_receipts]
        if not exact(actual, expected):
            errors.append('preservation:closed-receipt-chain')
        if base['recorded_package_files'] != 353:
            errors.append('preservation:recorded-package-count')
        if not exact(base['canonical_files'], old['canonical_files']):
            errors.append('preservation:closed-canonical-universe')
        if not exact(base['catalogue_baseline'], old['catalogue_baseline']):
            errors.append('preservation:catalogue-baseline')
        if base['recorded_on'] != APPROVAL_DATE:
            errors.append('preservation:recording-date')
        for record in base['receipts']:
            path = safe(record['path'])
            if sha(path) != record['sha256']:
                errors.append('preservation:receipt:' + record['path'])
                continue
            counts['receipts'] += 1
            entries = [r for r in read(path)['files'] if safe(r['path']).parent == path.parent]
            if len(entries) != record['files_checked']:
                errors.append('preservation:receipt-file-count:' + record['path'])
            for entry in entries:
                if sha(safe(entry['path'])) != entry['sha256']:
                    errors.append('preservation:historical:' + entry['path'])
                counts['package_files'] += 1
        for entry in base['canonical_files']:
            if sha(safe(entry['path'])) != entry['sha256']:
                errors.append('preservation:canonical:' + entry['path'])
            counts['canonical_files'] += 1
        if counts != {'receipts': 24, 'package_files': 353, 'canonical_files': 5}:
            errors.append('preservation:counts')
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        errors.append('preservation:input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


def validate_catalog(data=None, additions=None, approval=None, adapters=None, ledger=None,
                     baseline=None, check_parent=True, check_files=True):
    errors = []
    try:
        c = supplied(data, 'catalog.json')
        a = supplied(additions, 'additions.json')
        approval = supplied(approval, 'approval.json')
        adapters = supplied(adapters, 'source-adapters.json')
        ledger = supplied(ledger, 'application-ledger.json')
        baseline = supplied(baseline, 'preservation-baseline.json')
        inputs = dict(zip(INPUT_FILES, (approval, baseline, a, adapters, ledger)))
        p = read(PARENT / 'catalog.json')
        recommendations = read(RESEARCH / 'recommendations.json')
        research_sources = {r['id']: r for r in read(RESEARCH / 'sources.json')['observations']}
        if sha(PARENT / 'catalog.json') != PARENT_SHA:
            errors.append('parent:catalogue-seal')
        if sha(SCHEMA_PATH) != SCHEMA_SHA:
            errors.append('schema:file-seal')
        if sha(RESEARCH / 'recommendations.json') != RECOMMENDATIONS_SHA:
            errors.append('research:recommendations-seal')
        if sha(RESEARCH / 'sources.json') != SOURCES_SHA:
            errors.append('research:sources-seal')
        if check_files:
            errors.extend(input_seals(inputs))
        schema = read(SCHEMA_PATH)
        Draft202012Validator.check_schema(schema)
        # Bound diagnostics: uniqueItems can otherwise echo the entire spine.
        errors.extend('schema:' + e.json_path + ':' + str(e.validator) + ':' + e.message[:300] for e in
                      Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(c))
        # Retain schema errors, but also report independent semantic violations
        # where the input is structurally traversable. Malformed shapes fall
        # through to the guarded input exception below, never an approval.
        for key in p.keys() - {'positions', 'role_types', 'bodies', 'sources', 'coverage', 'created_on'}:
            if not exact(c[key], p[key]):
                errors.append('inheritance:' + key)
        if c['created_on'] != APPROVAL_DATE:
            errors.append('catalogue:snapshot-date')
        for key, count, total in [('positions', 633, 642), ('role_types', 215, 217),
                                  ('bodies', 269, 270), ('sources', 652, 663)]:
            if not exact(c[key][:count], p[key]):
                errors.append('inheritance:' + key)
            if not exact(c[key][count:], a[key]):
                errors.append('additions:' + key)
            if len(c[key]) != total:
                errors.append('catalogue:count:' + key)
        for index, (rid, pid, title, body, template) in enumerate(TARGETS):
            row = a['positions'][index]
            proposal = recommendations['proposals'][index]
            expected = {'id': pid, 'title': title, 'body_id': body, 'jurisdiction_id': 'AU',
                'government_level': 'commonwealth', 'record_kind': 'identifiable_position',
                'position_form': 'office', 'role_type_ids': [template],
                'function_facets': ['political_executive' if rid == 'R1' else 'parliamentary'],
                'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
                'canonical_entity_id': None, 'existence_basis': 'public_source_description',
                'current_status': 'not_assessed', 'vacancy_status': 'not_assessed',
                'observed_on': READ_DATE, 'valid_from': None, 'valid_to': None,
                'capacity': None, 'pool_boundary': None, 'review_status': 'unreviewed'}
            for key, value in expected.items():
                if not exact(row.get(key), value):
                    errors.append('position:' + rid + ':' + key)
            expected_evidence = []
            for sid in LABEL_SOURCES[index]:
                locator = research_sources[sid]['locator']
                if sid == 'dr-s01':
                    locator = PMC_LOCATORS[index]
                elif sid == 'dr-s06':
                    locator = ('State/Territory contact information table, Senator column, one-based data row '
                               + str({1: 27, 2: 76, 3: 25}[index]) + ': exact responsibility label only.')
                elif sid == 'dr-s14':
                    locator = ('Embedded Title / Minister table; rendered Title-column label '
                               + str({6: 58, 7: 59, 8: 81}[index]) + ': ' + title
                               + '. Compound and conflicting prose retained in the frozen review.')
                expected_evidence.append({'source_id': 'b19-' + sid, 'locator': locator,
                                          'claim_scope': 'existence_and_label_only'})
            if not exact(row['evidence'], expected_evidence):
                errors.append('position:' + rid + ':exact-label-evidence')
            if proposal['remaining_limits'] not in row['limitations']:
                errors.append('position:' + rid + ':approved-limits-retained')
        proposed_templates = recommendations['proposed_templates']
        expected_templates = [{k: t[k] for k in ('id', 'label', 'family_id', 'existence_rule')}
                              | {'status': 'analytical_template'} for t in proposed_templates]
        if not exact(a['role_types'], expected_templates):
            errors.append('templates:exact-approved-definitions')
        context = {'id': 'gpb-0270', 'label': 'Federal Executive Council',
                   'jurisdiction_id': 'AU', 'context_kind': 'institutional_context',
                   'canonical_entity_id': None, 'source_ids': ['b19-dr-s01', 'b19-dr-s02'],
                   'identity_status': 'provisional'}
        if not exact(a['bodies'], [context]):
            errors.append('context:exact-distinct-executive-council')
        if [s['id'] for s in a['sources']] != ['b19-' + s for s in SOURCE_IDS]:
            errors.append('sources:closed-eleven-html-observations')
        for sid, source in zip(SOURCE_IDS, a['sources']):
            original = research_sources[sid]
            for key, value in {'id': 'b19-' + sid, 'url': original['url'], 'title': original['title'],
                               'access_state': 'html_read', 'accessed_on': READ_DATE,
                               'locator': original['locator'], 'scope': original['claim_summary'],
                               'limits': original['limits'] + ' Adapted from the frozen 7 October research observation; no new read on the approval date.'}.items():
                if source.get(key) != value:
                    errors.append('source:' + sid + ':' + key)
            if original['access_state'] != 'html_read' or original['read_on'] != READ_DATE:
                errors.append('source:' + sid + ':read-provenance')
        if len(c['coverage']) != len(p['coverage']):
            errors.append('coverage:cell-count')
        for old, new in zip(p['coverage'], c['coverage']):
            expected = copy.deepcopy(old)
            if old['jurisdiction_id'] == 'AU' and old['domain'] in ('political_executive', 'legislature'):
                rows = a['positions'][:1] if old['domain'] == 'political_executive' else a['positions'][1:]
                expected['record_ids'] += [r['id'] for r in rows]
                row_ids = {r['id'] for r in rows}
                for decision in ledger['decisions']:
                    if decision['new_position_id'] in row_ids:
                        for evidence in decision['evidence']:
                            sid = evidence['catalogue_source_id']
                            if sid is not None and sid not in expected['source_ids']:
                                expected['source_ids'].append(sid)
            if not exact(new, expected):
                errors.append('coverage:exact-append-only')
        errors.extend(validate_application(approval, adapters, ledger, a, recommendations, research_sources))
        expected = module('b19_assembler', HERE / 'assemble_batch.py').build()
        if not exact(c, expected):
            errors.append('reproduction:catalogue')
        if errors:
            return errors
        if check_parent:
            for label, result in parent_gates().items():
                if result.get('ok') is not True:
                    errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
        # This private projection serves only the old generic validator. Actual
        # inherited PDF access states remain untouched and parent-gate checked.
        projected = copy.deepcopy(c)
        projected['schema_version'] = '0.1.0'
        for source in projected['sources']:
            if source['access_state'] == 'pdf_read':
                source['access_state'] = 'html_read'
        errors.extend(module('b19_core', CORE / 'validate.py').validate_catalog(projected, read(CORE / 'schema.json')))
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration) as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_application(approval, adapters, ledger, additions, recommendations, sources):
    """Semantic overlay checks, independent of catalogue builder equality."""
    errors = []
    actor = {'kind': 'assistant', 'role': 'P', 'human_review_claimed': False}
    template_ids = ['executive_council_vice_president', 'deputy_house_leader']
    boundaries = {'holders_included': False, 'aliases_approved': [], 'identity_cases_decided': 0,
                  'authority_edges_added': 0, 'canonical_import': False, 'database_writes': False,
                  'outreach': 'prohibited', 'mcp_deployment': False, 'new_source_reads_claimed': 0}
    expected_approval = {'schema_version': '0.1.0', 'recorded_on': APPROVAL_DATE,
        'approval_actor': 'user', 'recommendation_actor': actor,
        'approved_recommendations': {'file': '../deferred-role-review.2026-10-07/recommendations.json',
                                     'sha256': RECOMMENDATIONS_SHA},
        'admit_source_descriptions': ADMITTED, 'retain_holds': HOLDS,
        'approved_new_templates': template_ids, 'approved_new_context': 'Federal Executive Council',
        'boundaries': boundaries}
    if set(approval) != set(expected_approval) | {'user_instruction', 'scope'}:
        errors.append('approval:closed-field-set')
    for key, value in expected_approval.items():
        if not exact(approval.get(key), value):
            errors.append('approval:' + key)
    source_order = list(sources)
    def source_ref(sid):
        return {'file': '../deferred-role-review.2026-10-07/sources.json',
                'sha256': SOURCES_SHA, 'pointer': '/observations/' + str(source_order.index(sid))}
    if set(adapters) != {'recorded_on', 'new_source_reads_claimed', 'adapters', 'supplementary_not_projected', 'limits'}:
        errors.append('adapters:closed-field-set')
    for key, value in {'recorded_on': APPROVAL_DATE, 'new_source_reads_claimed': 0,
                       'supplementary_not_projected': ['dr-s03']}.items():
        if not exact(adapters.get(key), value):
            errors.append('adapters:' + key)
    expected_adapters = []
    for sid in SOURCE_IDS:
        s = sources[sid]
        expected_adapters.append({'catalogue_source_id': 'b19-' + sid, 'research_source_id': sid,
            'origin_ref': source_ref(sid), 'method': s['method'], 'attempted_on': READ_DATE,
            'read_on': READ_DATE, 'date_observations': s['date_observations'],
            'claim_summary': s['claim_summary'], 'limits': s['limits'],
            'new_read_claimed': False, 'dates_establish_position_validity': False})
    if not exact(adapters['adapters'], expected_adapters):
        errors.append('adapters:exact-provenance-date-and-scope-projection')
    expected_top = {'recorded_on': APPROVAL_DATE, 'recommendation_actor': actor,
        'approval_actor': 'user', 'approval_ref': 'approval.json', 'continuing_holds': HOLDS,
        'aliases_approved': [], 'identity_cases_decided': 0, 'authority_edges_added': 0,
        'new_source_reads_claimed': 0, 'historical_ledgers_unchanged': True}
    if set(ledger) != set(expected_top) | {'decisions', 'template_admissions', 'context_admission', 'supersession_scope'}:
        errors.append('ledger:closed-field-set')
    for key, value in expected_top.items():
        if not exact(ledger.get(key), value):
            errors.append('ledger:' + key)
    if [d['decision_id'] for d in ledger['decisions']] != ADMITTED + HOLDS:
        errors.append('ledger:closed-eleven-decision-universe')
    for index, (decision, proposal) in enumerate(zip(ledger['decisions'], recommendations['proposals'])):
        admitted = index < 9
        rid = proposal['id']
        expected_evidence = []
        for e in proposal['evidence']:
            s = sources[e['source_id']]
            expected_evidence.append({'source_id': s['id'], 'claim_scope': e['claim_scope'],
                'origin_ref': source_ref(s['id']),
                'catalogue_source_id': 'b19-' + s['id'] if s['id'] in SOURCE_IDS else None,
                'role': 'label_evidence' if admitted and s['id'] in LABEL_SOURCES[index] else
                        'supplementary_text_only' if s['id'] == 'dr-s03' else 'context_or_hold_evidence',
                'locator': s['locator'], 'limits': s['limits']})
        expected = {'decision_id': rid, 'decision': 'admit_source_description' if admitted else 'retain_hold',
            'decision_applied': True, 'approved_by': 'user', 'approved_on': APPROVAL_DATE,
            'new_position_id': TARGETS[index][1] if admitted else None, 'catalogue_record_created': admitted,
            'title': proposal['title'], 'title_kind': 'research_category' if rid == 'R11' else 'exact_published_label',
            'origin_id': proposal['origin_id'], 'origin_ref': proposal['origin_ref'],
            'recommendation_ref': {'file': '../deferred-role-review.2026-10-07/recommendations.json',
                                   'sha256': RECOMMENDATIONS_SHA, 'pointer': '/proposals/' + str(index)},
            'body_id': 'gpb-0270' if index == 0 else proposal['proposed_context'],
            'role_type_id': proposal['proposed_role_template'],
            'accepted_scope': 'published_label_and_bounded_analytical_classification' if admitted else None,
            'justification': proposal['justification'], 'remaining_limits': proposal['remaining_limits'],
            'evidence': expected_evidence, 'record_guards': proposal['record_guards'],
            'variant_deferral_exception': {'template_id': 'shadow_minister', 'only_this_description': True,
                'identity_outcome': None, 'alias_approved': False, 'frozen_variant_observations_unchanged': True}
                if rid in ('R7', 'R8', 'R9') else None}
        if set(decision) != set(expected):
            errors.append('ledger:' + rid + ':closed-field-set')
        for key, value in expected.items():
            if not exact(decision.get(key), value):
                errors.append('ledger:' + rid + ':' + key)
    expected_templates = [{'template_id': t['id'], 'approved_under': t['depends_on'],
                           'scope': 'analytical_template_only'} for t in recommendations['proposed_templates']]
    if not exact(ledger['template_admissions'], expected_templates):
        errors.append('ledger:bounded-template-admissions')
    expected_context = {'proposed_id': 'proposed_federal_executive_council', 'body_id': 'gpb-0270',
                        'approved_under': ['R1'], 'limits': recommendations['proposed_contexts'][0]['limits']}
    if not exact(ledger['context_admission'], expected_context):
        errors.append('ledger:bounded-context-admission')
    return errors


def parent_gates():
    return {
        'parent_batch18': module('b19_parent_gate', PARENT / 'validate_batch.py').validate_release(),
        'frozen_research': module('b19_research_gate', RESEARCH / 'validate_research.py').validate(),
    }


def summary():
    c = read(HERE / 'catalog.json')
    return {'descriptions': len(c['positions']),
        'identifiable_descriptions': sum(r['record_kind'] == 'identifiable_position' for r in c['positions']),
        'pools': sum(r['record_kind'] != 'identifiable_position' for r in c['positions']),
        'role_templates': len(c['role_types']), 'used_role_templates': len({t for p in c['positions'] for t in p['role_type_ids']}),
        'contexts': len(c['bodies']), 'sources': len(c['sources']),
        'sources_by_access': dict(Counter(r['access_state'] for r in c['sources'])),
        'new_descriptions': 9, 'new_templates': 2, 'new_contexts': 1,
        'adopted_html_source_observations': 11, 'new_source_reads': 0,
        'coverage': dict(Counter(r['status'] for r in c['coverage'])),
        'accepted_shadow_source_descriptions': 49, 'continuing_holds': HOLDS,
        'individual_identity_cases_approved': 0, 'aliases_approved': 0,
        'canonical_import': False}


def dependencies():
    return ([SCHEMA_PATH] + [PARENT / f for f in ('catalog.json', 'verification.json', 'batch-manifest.json', 'validate_batch.py')]
            + [RESEARCH / f for f in RESEARCH_FILES] + [HERE / f for f in INPUT_FILES]
            + [HERE / 'assemble_batch.py'])


def validate_manifest(manifest=None):
    errors = []
    try:
        m = supplied(manifest, 'batch-manifest.json')
        expected = {str(p.relative_to(ROOT)) for p in dependencies()}
        actual = [r['path'] for r in m['dependencies']]
        if set(actual) != expected or len(actual) != len(expected):
            errors.append('manifest:dependency-set')
        for entry in m['dependencies']:
            if sha(safe(entry['path'])) != entry['sha256']:
                errors.append('manifest:hash:' + entry['path'])
        if not exact(m['counts'], summary()):
            errors.append('manifest:counts')
        if m['added_position_ids'] != [t[1] for t in TARGETS]:
            errors.append('manifest:position-ids')
        if m['continuing_holds'] != HOLDS:
            errors.append('manifest:holds')
    except (OSError, ValueError, KeyError, TypeError) as exc:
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
    return {'ok': not errors, 'errors': errors, 'checks': checks,
            'summary': summary() if not errors else None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=HERE / 'catalog.json')
    args = parser.parse_args()
    result = validate_release(read(args.catalog))
    print(json.dumps(result, indent=2))
    raise SystemExit(not result['ok'])
