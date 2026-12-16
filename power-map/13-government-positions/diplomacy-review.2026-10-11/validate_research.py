"""Read-only gate for the bounded, unapplied diplomatic-office research review.

This verifies a frozen selection and its internal safeguards, not live source
truth, national coverage, legal establishment, or approval to populate.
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
OBSERVED = '2026-10-11'
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652']
ACTOR = dict(kind='assistant', role='P', human_review_claimed=False)
BOUNDARIES = dict(catalogue_changed=False, catalogue_descriptions=665, new_position_ids_allocated=False,
                  population_applied=False, holders_retained=False, identity_cases_decided=0,
                  aliases_approved=False, authority_edges_added=False, canonical_changed=False,
                  database_writes=False, outreach='prohibited', mcp_deployment=False)
GUARDS = dict(identity_status='provisional', classification_status='analyst_proposed',
              current_status='not_assessed', vacancy_status='not_assessed', valid_from=None,
              valid_to=None, capacity=None, holder=None, canonical_entity_id=None,
              aliases_approved=[], identity_cases_approved=0)
EXPECTED = [
    ('DP1', 'Ambassador to Japan', 'dp-context-tokyo', 'ambassador', 'dp-s01', 'dp-u-tokyo', 'dp-o01'),
    ('DP2', 'Deputy Ambassador', 'dp-context-tokyo', 'diplomatic_mission_deputy', 'dp-s01', 'dp-u-tokyo', 'dp-o02'),
    ('DP3', 'High Commissioner', 'dp-context-wellington', 'high_commissioner', 'dp-s02', 'dp-u-wellington', 'dp-o03'),
    ('DP4', 'Deputy High Commissioner', 'dp-context-wellington', 'diplomatic_mission_deputy', 'dp-s02', 'dp-u-wellington', 'dp-o04'),
    ('DP5', 'Permanent Representative and Ambassador to the United Nations', 'dp-context-un-new-york', 'permanent_representative', 'dp-s03', 'dp-u-un', 'dp-o05'),
    ('DP6', 'Deputy Permanent Representative and Ambassador to the United Nations', 'dp-context-un-new-york', 'diplomatic_mission_deputy', 'dp-s03', 'dp-u-un', 'dp-o06'),
    ('DP7', 'Consul-General Los Angeles', 'dp-context-los-angeles', 'consul_general', 'dp-s04', 'dp-u-la', 'dp-o07'),
]
SOURCE_URLS = dict(zip(('dp-s%02d' % i for i in range(1, 17)), [
    'https://japan.embassy.gov.au/tkyo/ourpeople.html',
    'https://www.directory.gov.au/portfolios/foreign-affairs-and-trade/department-foreign-affairs-and-trade/dfat-overseas-representation/n/new-zealand/wellington',
    'https://unny.mission.gov.au/unny/aboutus.html',
    'https://usa.embassy.gov.au/people/consul-general-los-angeles',
    'https://japan.embassy.gov.au/tkyo/aboutus.html',
    'https://www.dfat.gov.au/about-us/our-locations/missions/australian-high-commission-new-zealand',
    'https://newzealand.embassy.gov.au/wltn/aboutus.html',
    'https://www.dfat.gov.au/about-us/our-locations/missions/australian-mission-to-the-united-nations-in-new-york',
    'https://www.dfat.gov.au/about-us/our-locations/missions/Pages/australian-consulate-general-in-los-angeles-united-states-of-america',
    'https://usa.embassy.gov.au/our-locations',
    'https://japan.embassy.gov.au/tkyo/Ambassador.html',
    'https://www.directory.gov.au/portfolios/foreign-affairs-and-trade/department-foreign-affairs-and-trade/dfat-overseas-representation/j/japan/tokyo',
    'https://unny.mission.gov.au/unny/100721HOM.html',
    'https://unny.mission.gov.au/unny/250626_Deputy_Permanent_Representative.html',
    'https://www.dfat.gov.au/about-us/our-people/homs/Pages/consul-general-in-the-united-states-of-america-los-angeles',
    'https://unny.mission.gov.au/unny/australia.html',
]))
DATES = {
    'dp-s01': [('holder_appointment_event', '2026-01', 'month'), ('holder_commencement_event', '2025-07', 'month')],
    'dp-s02': [('source_updated', '2026-03-05', 'day')],
    'dp-s07': [('holder_commencement_event', '2025-03-20', 'day')],
    'dp-s12': [('source_updated', '2026-03-05', 'day')],
    'dp-s13': [('holder_posting_event', '2023-07', 'month')],
}
CONTEXTS = {
    'dp-context-tokyo': ('embassy', 'Tokyo', 'Japan', 'Japan', 'bilateral_country', ['dp-s01', 'dp-s05']),
    'dp-context-wellington': ('high_commission', 'Wellington', 'New Zealand', 'New Zealand', 'bilateral_country', ['dp-s02', 'dp-s06', 'dp-s07']),
    'dp-context-un-new-york': ('multilateral_mission', 'New York', 'United States', 'United Nations', 'international_organisation', ['dp-s03', 'dp-s08', 'dp-s16']),
    'dp-context-los-angeles': ('consulate_general', 'Los Angeles', 'United States of America', None, None, ['dp-s04', 'dp-s09', 'dp-s10']),
}
UNIVERSES = {
    'dp-u-tokyo': ('dp-context-tokyo', 'dp-s01', 2),
    'dp-u-wellington': ('dp-context-wellington', 'dp-s02', 2),
    'dp-u-un': ('dp-context-un-new-york', 'dp-s03', 2),
    'dp-u-la': ('dp-context-los-angeles', 'dp-s04', 1),
}
SOURCE_KEYS = set('id label url publisher purpose access_state method attempted_on read_on locator claim_summary date_observations source_publication_date source_updated_date source_binary_archived source_snapshot limits'.split())
PROPOSAL_KEYS = set('id title context_id role_type_id family_id jurisdiction_id source_id universe_id occurrence_id locator recommendation decision_status applied proposed_position_id position_form position_form_basis function_facets duty_research_status rationale limits record_guards'.split())
BASE_PATH = '../population-batch-21.2026-10-11/catalog.json'
BASE_SHA = 'cbc02a19ae45b1b2c835bd51c1274dfca2ee3c1979044d9f3c6bcc32c293a174'
# Explicit roots frozen before this review. Later sibling batches must remain
# possible without invalidating the historical review or trusting its baseline
# to choose which historical directories deserve preservation.
PRIOR_ROOTS = (
    'coverage-checkpoint.2026-10-07', 'coverage-foundations.2026-10-07',
    'deferred-role-review.2026-10-07', 'identity-implementation.2026-10-07',
    'identity-review.2026-10-07', 'political-staff-review.2026-10-11',
    'population-batch-02.2026-10-05', 'population-batch-03.2026-10-05',
    'population-batch-04.2026-10-05', 'population-batch-05.2026-10-05',
    'population-batch-06.2026-10-05', 'population-batch-07.2026-10-05',
    'population-batch-08.2026-10-05', 'population-batch-09.2026-10-05',
    'population-batch-10.2026-10-05', 'population-batch-11.2026-10-07',
    'population-batch-12.2026-10-07', 'population-batch-13.2026-10-07',
    'population-batch-14.2026-10-07', 'population-batch-15.2026-10-07',
    'population-batch-16.2026-10-07', 'population-batch-17.2026-10-07',
    'population-batch-18.2026-10-07', 'population-batch-19.2026-10-08',
    'population-batch-20.2026-10-09', 'population-batch-21.2026-10-11',
    'review-application.2026-10-07', 'sa-nt-chart-review.2026-10-08',
    'sa-nt-chart-supplement.2026-10-09', 'spine.v0.1.0',
)
PRIOR_ROOT_FILES = ()  # No immutable root-level files; area README is navigation.


def prior_file_inventory(root=ROOT):
    """Scan only independently pinned historical roots, allowing later siblings."""
    root = Path(root)
    area = root / 'power-map/13-government-positions'
    files = set()
    for name in PRIOR_ROOTS:
        for path in (area / name).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                files.add(str(path.relative_to(root)))
    for name in PRIOR_ROOT_FILES:
        path = area / name
        if path.is_file():
            files.add(str(path.relative_to(root)))
    return files


def load_documents(package=HERE):
    """Load the six JSON inputs; validate() turns read/parse failures into errors."""
    return {name: json.loads((Path(package) / (name + '.json')).read_text()) for name in FILES}


def validate(documents=None, package=HERE, root=ROOT, check_files=True):
    """Return {ok, errors, checks}; never mutate input documents or disk."""
    errors, counts = [], {}

    def check(condition, message):
        if not condition:
            errors.append(message)

    def index(rows, label):
        check(isinstance(rows, list), label + ': expected list')
        result = {}
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict) or not isinstance(row.get('id'), str):
                errors.append(label + ': malformed row/id')
                continue
            check(row['id'] not in result, label + ': duplicate id ' + row['id'])
            result[row['id']] = row
        return result

    def hash_ref(ref, label):
        try:
            check(isinstance(ref, dict), label + ': expected reference object')
            if not isinstance(ref, dict):
                return None
            rel = ref['path']
            if not isinstance(rel, str) or not isinstance(ref['sha256'], str):
                raise ValueError('path/hash must be strings')
            check(bool(re.fullmatch('[0-9a-f]{64}', ref['sha256'])), label + ': invalid sha256')
            path = (Path(root) / rel).resolve()
            inside = not Path(rel).is_absolute() and path.is_relative_to(Path(root).resolve())
            check(inside, label + ': path outside root or absolute')
            if not inside:
                return None
            check(hashlib.sha256(path.read_bytes()).hexdigest() == ref['sha256'], label + ': hash mismatch ' + rel)
            return path
        except (KeyError, TypeError, OSError, ValueError) as exc:
            errors.append(label + ': invalid/missing reference: ' + str(exc))
            return None

    try:
        d = load_documents(package) if documents is None else documents
        s, src, r, u, g, b = (d[name] for name in FILES)
        check(s['status'] == 'research_authorized_decisions_pending', 'scope: approval boundary')
        check(r['status'] == 'pending_user_review', 'recommendations: approval boundary')
        check(u['status'] == 'research_reconciliation_not_population', 'universes: population boundary')
        check(g['status'] == 'open_research_gaps', 'gaps: status')
        for obj in (s, r):
            check(obj['approval_actor'] is None and obj['recommendation_actor'] == ACTOR, 'actor: recommendation is not human approval')
        for obj in (s, r, g):
            check(obj['boundaries'] == BOUNDARIES, 'boundaries: unapplied/no-writes invariant')
        for obj in (s, r, u, g, b):
            check(obj['recorded_on'] == OBSERVED, 'recorded date')
        check(s['retained_holds'] == r['retained_holds'] == g['retained_prior_holds'] == HOLDS, 'holds: changed')
        check(s['maximum_contexts'] == 4 and s['maximum_candidates_per_context'] == 3, 'scope: ceilings')
        check((s['jurisdiction'], s['family'], s['coverage_domain']) == ('AU', 'diplomatic', 'diplomacy'), 'scope: family/domain/jurisdiction')
        check([x['kind'] for x in s['research_targets']] == ['embassy', 'high_commission', 'multilateral_mission', 'consulate_general'], 'scope: four target kinds')
        sources = index(src['observations'], 'sources')
        contexts = index(r['contexts'], 'contexts')
        proposals = index(r['proposals'], 'proposals')
        universes = index(u['universes'], 'universes')
        occurrences = index(u['occurrences'], 'occurrences')
        check(set(sources) == set(SOURCE_URLS), 'sources: exact sixteen observations')
        check(set(contexts) == set(CONTEXTS), 'contexts: exact four settings')
        check(set(proposals) == {x[0] for x in EXPECTED}, 'proposals: exact seven descriptions')
        check(set(universes) == set(UNIVERSES), 'universes: exact four selections')
        check(set(occurrences) == {x[6] for x in EXPECTED}, 'occurrences: exact seven selections')
        check(src['observed_on'] == OBSERVED and src['holders_retained'] is False, 'sources: observation/privacy')
        check(src['unread_attachments'] == [], 'sources: no inspected/archived attachments')
        for ident, row in sources.items():
            check(set(row) == SOURCE_KEYS, ident + ': source fields')
            check(row['url'] == SOURCE_URLS.get(ident), ident + ': pinned source URL')
            check(row['access_state'] == 'html_read' and row['method'] == 'web_read' and row['source_binary_archived'] is False, ident + ': evidence type')
            check(row['read_on'] == row['attempted_on'] == OBSERVED, ident + ': observation date')
            check(bool(row['locator']) and bool(row['publisher']) and bool(row['limits']), ident + ': provenance and limits')
            expected_purpose = ('primary_title' if ident in {'dp-s01', 'dp-s02', 'dp-s03', 'dp-s04'} else
                                'scope_control' if ident == 'dp-s10' else
                                'corroborating_control' if ident in {'dp-s11', 'dp-s12', 'dp-s13', 'dp-s14', 'dp-s15'} else 'context_control')
            check(row['purpose'] == expected_purpose, ident + ': source purpose')
            dates = row['date_observations']
            check([(x['kind'], x['value'], x['precision']) for x in dates] == DATES.get(ident, []), ident + ': exact typed dates')
            for dt in dates:
                check(set(dt) == {'kind', 'value', 'precision', 'subject', 'locator', 'role_validity_inferred'}, ident + ': date fields')
                check(dt['role_validity_inferred'] is False and bool(dt['subject']) and bool(dt['locator']), ident + ': event is not validity')
                if dt['precision'] == 'month':
                    check(bool(re.fullmatch(r'\d{4}-\d{2}', dt['value'])), ident + ': month precision')
                    date.fromisoformat(dt['value'] + '-01')
                else:
                    check(dt['precision'] == 'day', ident + ': date precision')
                    date.fromisoformat(dt['value'])
            check(row['source_publication_date'] is None, ident + ': no publication date observed')
            check(row['source_updated_date'] == ('2026-03-05' if ident in {'dp-s02', 'dp-s12'} else None), ident + ': source-update date')
        for ident, ctx in contexts.items():
            kind, city, country, target, target_kind, source_ids = CONTEXTS[ident]
            check(ctx['status'] == 'proposed_unapproved' and ctx['jurisdiction_id'] == 'AU' and ctx['context_kind'] == 'institutional_context', ident + ': context status/jurisdiction')
            check(ctx['canonical_entity_id'] is None and ctx['proposed_body_id'] is None and ctx['holder_retained'] is False and ctx['identity_status'] == 'provisional', ident + ': identity/holder guard')
            check(ctx['legal_identity_status'] == ctx['employment_status'] == 'not_assessed', ident + ': legal/employment guard')
            check(ctx['formal_accreditation'] is None and ctx['consular_district'] is None, ident + ': accreditation/district not inferred')
            check(ctx['source_ids'] == source_ids and ctx['kind'] == kind, ident + ': context kind/sources')
            check((ctx['host_location']['city'], ctx['host_location']['country']) == (city, country), ident + ': host geography')
            check((ctx['representation_target'], ctx['representation_target_kind']) == (target, target_kind), ident + ': representation is not host geography')
            expected_basis = ('not_assessed_for_consular_context' if ident == 'dp-context-los-angeles' else 'published_mission_remit_not_formal_accreditation')
            check(ctx['representation_target_basis'] == expected_basis, ident + ': representational basis')
            country_basis = ('analyst_geographic_normalization_from_New_York_NY_not_source_country_field' if ident == 'dp-context-un-new-york' else 'source_reported')
            check(ctx['host_location']['country_basis'] == country_basis, ident + ': country source versus analyst normalization')
            if ident == 'dp-context-un-new-york':
                check(bool(ctx['host_location']['normalization_note']), ident + ': normalization note')
            expected_members = [x[0] for x in EXPECTED if x[2] == ident]
            check(ctx['depends_on'] == expected_members, ident + ': context membership')
        collective = contexts['dp-context-wellington']['collective_coverage_caution']
        check(collective == dict(source_id='dp-s07', places=['New Zealand', 'Tokelau', 'Pitcairn Islands'], subjects='Wellington High Commission and Auckland Consulate-General collectively', allocation_to_individual_office=False), 'Wellington: collective remit must not become individual allocation')
        area = contexts['dp-context-los-angeles']['service_area']
        check(area == dict(source_id='dp-s10', kind='published_consular_and_passport_service_scope', places=['Alaska', 'Arizona', 'Southern California', 'Colorado', 'New Mexico', 'southern Nevada (Las Vegas and Clark County)', 'Utah'], formal_district_inferred=False), 'Los Angeles: service area is not formal district')
        for ident, title, context, template, source, universe, occurrence in EXPECTED:
            p = proposals.get(ident, {})
            check(set(p) == PROPOSAL_KEYS, ident + ': unexpected/missing fields')
            check([p.get(k) for k in ('title', 'context_id', 'role_type_id', 'source_id', 'universe_id', 'occurrence_id')] == [title, context, template, source, universe, occurrence], ident + ': exact title/template/references')
            check(p.get('family_id') == 'diplomatic' and p.get('jurisdiction_id') == 'AU', ident + ': family/jurisdiction')
            check(p.get('record_guards') == GUARDS and p.get('applied') is False and p.get('proposed_position_id') is None, ident + ': unapproved identity/currentness/holder guard')
            check(p.get('decision_status') == 'pending_user_review' and p.get('recommendation') == 'propose_description', ident + ': decision boundary')
            check(p.get('position_form') == 'office' and bool(p.get('position_form_basis')), ident + ': analytical office form')
            check(p.get('function_facets') == ['unknown'] and p.get('duty_research_status') == 'not_assessed', ident + ': duties not inferred from remit')
            check(all(isinstance(p.get(k), str) and p[k].strip() for k in ('locator', 'rationale', 'limits')), ident + ': evidence and caution text')
            o = occurrences.get(occurrence, {})
            check(set(o) == {'id', 'universe_id', 'source_id', 'context_id', 'title', 'locator', 'disposition', 'proposal_id', 'applied'}, ident + ': occurrence fields')
            check([o.get(k) for k in ('title', 'universe_id', 'source_id', 'context_id', 'proposal_id')] == [title, universe, source, context, ident], ident + ': occurrence reconciliation')
            check(o.get('disposition') == 'proposed_addition' and o.get('applied') is False and o.get('locator') == p.get('locator'), ident + ': unapplied title occurrence')
        check(r['new_templates'] == [], 'no new templates')
        check(r['conditional_counts_if_all_approved'] == dict(new_descriptions=7, catalogue_descriptions=672, new_source_scoped_contexts=4, catalogue_contexts=277, new_templates=0, templates=217, used_templates=104), 'conditional counts')
        for ident, v in universes.items():
            context, source, n = UNIVERSES[ident]
            check(v['context_id'] == context and v['source_ids'] == [source], ident + ': one exact source/edition')
            check(v['kind'] == 'publicly_enumerated_positions' and v['jurisdiction_id'] == 'AU', ident + ': selection kind/jurisdiction')
            check(v['national_denominator'] is False and v['institutional_completeness'] == 'unknown', ident + ': not whole mission/nation')
            check(v['scope_complete_transcription'] is True and v['observed_on'] == OBSERVED and v['source_publication_date'] is None, ident + ': selected transcription/date')
            check(v['expected_occurrences'] == n == sum(o['universe_id'] == ident for o in occurrences.values()), ident + ': exact count')
            check(all(isinstance(v[k], str) and v[k].strip() for k in ('extraction_scope', 'edition', 'counting_unit', 'inclusion_rule')), ident + ': explicit universe scope')
            expected_dates = [dict(source_id=source, **x) for x in sources[source]['date_observations']] if ident == 'dp-u-wellington' else []
            check(v['date_observations'] == expected_dates, ident + ': page update only; no events promoted to universe dates')
        check(Counter(o['proposal_id'] for o in occurrences.values()) == {x[0]: 1 for x in EXPECTED}, 'one occurrence per proposal')
        check(u['reconciliation'] == dict(selected_title_occurrences=7, proposed_additions=7, reuses=0, duplicates=0, deferred_occurrences=0, excluded_occurrences=0, unreconciled=0), 'exact reconciliation totals')
        gaps = index(g['gaps'], 'gaps')
        check(set(gaps) == {'DG' + str(i) for i in range(1, 10)}, 'nine recorded gaps')
        for gap in gaps.values():
            check(gap['status'] == 'open' and set(gap['source_ids']) <= sources.keys() and set(gap['related_proposals']) <= proposals.keys(), 'gap: status/references')
        for key, n in (('prior_package_files', 453), ('canonical_files', 5), ('receipts', 30)):
            refs = b[key]
            check(isinstance(refs, list) and len(refs) == n and len({x['path'] for x in refs}) == n, 'baseline: exact unique ' + key)
            for ref in refs:
                check(set(ref) == {'path', 'sha256'} and isinstance(ref['path'], str) and isinstance(ref['sha256'], str) and bool(re.fullmatch('[0-9a-f]{64}', ref['sha256'])), 'baseline: reference shape/hash')
        check(b['prior_receipt_errors'] == [] and b['recorded_receipt_references_checked'] == 423, 'baseline: receipt totals')
        check(b['navigation_before']['path'] == 'power-map/13-government-positions/README.md', 'baseline: mutable navigation only')
        base = r['base_catalogue']
        check(base == dict(path=BASE_PATH, sha256=BASE_SHA, descriptions=665), 'base catalogue: exact frozen parent')
        if check_files:
            # Enumerate independently; matching only supplied references would
            # permit a coordinated omission/replacement of an unreceipted file.
            actual_prior = prior_file_inventory(root)
            check({ref['path'] for ref in b['prior_package_files']} == actual_prior,
                  'baseline: prior file inventory mismatch')
            check({ref['path'] for ref in b['receipts']} == {
                p for p in actual_prior if Path(p).name == 'verification.json'
            }, 'baseline: prior receipt inventory mismatch')
            for key in ('prior_package_files', 'canonical_files', 'receipts'):
                for ref in b[key]:
                    hash_ref(ref, key)
                counts[key] = len(b[key])
            refs = 0
            for ref in b['receipts']:
                path = hash_ref(ref, 'receipt')
                if path is None:
                    continue
                try:
                    receipt = json.loads(path.read_text())
                    for item in receipt['files']:
                        if item['path'] != b['navigation_before']['path']:
                            hash_ref(item, 'receipt file')
                            refs += 1
                except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                    errors.append('receipt: malformed or missing: ' + str(exc))
            counts['receipt_file_references'] = refs
            check(refs == 423, 'receipt: checked reference total')
            path = (Path(package) / base['path']).resolve()
            inside = path.is_relative_to(Path(root).resolve())
            check(inside, 'base catalogue: outside root')
            if inside:
                check(hashlib.sha256(path.read_bytes()).hexdigest() == BASE_SHA, 'base catalogue: hash')
                catalogue = json.loads(path.read_text())
                check(len(catalogue['positions']) == 665 and len(catalogue['bodies']) == 273, 'base catalogue: unchanged dimensions')
                templates = {t['id'] for t in catalogue['role_types'] if t['family_id'] == 'diplomatic'}
                check(all(p['role_type_id'] in templates for p in proposals.values()), 'existing diplomatic templates')
                check(not any(set(p['role_type_ids']) & templates for p in catalogue['positions']), 'base catalogue: diplomatic descriptions not yet applied')
                used_before = {role for p in catalogue['positions'] for role in p['role_type_ids']}
                check(len(used_before | {p['role_type_id'] for p in proposals.values()}) == 104, 'conditional template usage')
    except (KeyError, TypeError, ValueError, OSError, AttributeError, IndexError, OverflowError) as exc:
        errors.append('malformed or missing package data: ' + str(exc))
    return dict(ok=not errors, errors=errors, checks=counts)


def main():
    result = validate()
    print(json.dumps(result, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
