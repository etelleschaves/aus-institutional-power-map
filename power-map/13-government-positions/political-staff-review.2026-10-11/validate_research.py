"""Read-only gate for the bounded, unapplied political-staff research package."""
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILES = ('scope', 'sources', 'recommendations', 'source-universes', 'gaps', 'preservation-baseline')
HOLDS = ['C3', 'R10', 'R11', 'gpo-0648', 'gpo-0650', 'gpo-0651', 'gpo-0652']
BOUNDARIES = dict(catalogue_changed=False, catalogue_descriptions=661, new_position_ids_allocated=False,
                  population_applied=False, holders_retained=False, identity_cases_decided=0,
                  aliases_approved=False, authority_edges_added=False, canonical_changed=False,
                  database_writes=False, outreach='prohibited', mcp_deployment=False)
EXPECTED = [
    ('PS1', 'Media and Digital Adviser - Adviser 3', 'Media and Digital Adviser', 'Adviser 3', 'ps-context-ministerial', 'political_media_adviser', 'ps-s01'),
    ('PS2', 'Chief of Staff and Principal Adviser', 'Chief of Staff and Principal Adviser', None, 'ps-context-opposition', 'political_chief_of_staff', 'ps-s02'),
    ('PS3', 'Electorate Officer - Policy and Engagement Support', 'Electorate Officer - Policy and Engagement Support', 'EOA', 'ps-context-electorate', 'electorate_officer', 'ps-s03'),
    ('PS4', 'Executive Assistant', 'Executive Assistant', 'EOB', 'ps-context-electorate', 'electorate_officer', 'ps-s04'),
]
SOURCE_URLS = dict(zip(('ps-s%02d' % i for i in range(1, 11)), [
    'https://www.pwss.gov.au/node/539',
    'https://pmtranscripts.pmc.gov.au/release/transcript-16175',
    'https://www.pwss.gov.au/node/577', 'https://www.pwss.gov.au/node/594',
    'https://maps.finance.gov.au/pay-and-employment',
    'https://www.pwss.gov.au/hr/recruitment/recruiting-staff',
    'https://www.pwss.gov.au/hr/recruitment/employment-type',
    'https://www.apsc.gov.au/publication/departmental-liaison-officers',
    'https://www.pwss.gov.au/hr/office-restructure',
    'https://peo.gov.au/understand-our-parliament/your-questions-on-notice/questions/how-many-staff-work-in-a-senator-or-members-office-and-what-do-they-do',
]))


def load_documents(package=HERE):
    return {name: json.loads((Path(package) / (name + '.json')).read_text()) for name in FILES}


def validate(documents=None, package=HERE, root=ROOT, check_files=True):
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
            path = (Path(root) / ref['path']).resolve()
            check(path.is_relative_to(Path(root).resolve()), label + ': path outside root')
            if not path.is_relative_to(Path(root).resolve()):
                return None
            check(hashlib.sha256(path.read_bytes()).hexdigest() == ref['sha256'], label + ': hash mismatch ' + ref['path'])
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
        for obj in (s, r):
            check(obj['approval_actor'] is None and obj['recommendation_actor'] == dict(kind='assistant', role='P', human_review_claimed=False), 'actor: assistant recommendation must not become approval')
        for obj in (s, r, g):
            check(obj['boundaries'] == BOUNDARIES, 'boundaries: unapplied/no-writes invariant')
        check(s['retained_holds'] == r['retained_holds'] == g['retained_prior_holds'] == HOLDS, 'holds: changed')
        check(s['maximum_contexts'] == 3 and s['maximum_candidates_per_context'] == 6, 'scope: ceiling')
        check(s['jurisdiction'] == 'AU' and s['family'] == 'political_staff', 'scope: jurisdiction/family')
        sources = index(src['observations'], 'sources')
        contexts = index(r['contexts'], 'contexts')
        proposals = index(r['proposals'], 'proposals')
        universes = index(u['universes'], 'universes')
        occurrences = index(u['occurrences'], 'occurrences')
        check(len(sources) == 10 and len(contexts) == 3 and len(universes) == 4, 'research dimensions')
        check(set(proposals) == {'PS1', 'PS2', 'PS3', 'PS4'}, 'four unsplit proposals required')
        check(src['observed_on'] == '2026-10-11' and src['holders_retained'] is False, 'sources: observation/privacy')
        for row in sources.values():
            check(row['access_state'] == 'html_read' and row['source_binary_archived'] is False, 'source: evidence type')
            check(row['read_on'] == row['attempted_on'] == '2026-10-11', 'source: observation date')
            check(row['url'].startswith('https://') and bool(row['locator']), 'source: URL/locator')
            for dt in row['date_observations']:
                date.fromisoformat(dt['value'])
                check(dt['kind'] in {'advertisement_closing', 'publication_date', 'source_last_updated'} and bool(dt['locator']), 'source: typed date')
        check([sources[f'ps-s0{i}']['date_observations'][0]['value'] for i in range(1, 5)] == ['2026-07-26', '2008-10-10', '2026-10-04', '2026-10-22'], 'source: primary dates')
        check([sources[f'ps-s0{i}']['date_observations'][0]['kind'] for i in range(1, 5)] == ['advertisement_closing', 'publication_date', 'advertisement_closing', 'advertisement_closing'], 'source: primary date kinds')
        check({ident: row['url'] for ident, row in sources.items()} == SOURCE_URLS, 'source: exact evidence documents')
        check(set(x['kind'] for x in contexts.values()) == set(s['selected_context_kinds']) == {'ministerial_office', 'opposition_office', 'electorate_office'}, 'contexts: three selected kinds')
        for ctx in contexts.values():
            check(ctx['status'] == 'proposed_unapproved' and ctx['jurisdiction_id'] == 'AU' and ctx['context_kind'] == 'institutional_context', 'context: scope/status')
            check(ctx['canonical_entity_id'] is None and ctx['proposed_body_id'] is None and ctx['holder_retained'] is False and ctx['identity_status'] == 'provisional', 'context: no identity/holder promotion')
            check(set(ctx['source_ids']) <= sources.keys() and bool(ctx['source_ids']), 'context: source reference')
            check(set(ctx['depends_on']) == {p['id'] for p in proposals.values() if p['context_id'] == ctx['id']}, 'context: proposal membership')
        guards = dict(identity_status='provisional', classification_status='analyst_proposed', current_status='not_assessed', vacancy_status='not_assessed', valid_from=None, valid_to=None, capacity=None, holder=None, canonical_entity_id=None, aliases_approved=[], identity_cases_approved=0)
        for ident, title, phrase, grade, ctx, template, source in EXPECTED:
            p = proposals.get(ident, {})
            check(set(p) == {'id', 'title', 'role_phrase', 'classification_qualifier', 'context_id', 'proposed_role_template', 'source_ids', 'title_treatment', 'justification', 'description_kind', 'limits', 'recommendation', 'decision_status', 'applied', 'proposed_position_id', 'position_form', 'record_guards'}, ident + ': unexpected/missing fields')
            check([p.get(k) for k in ('title', 'role_phrase', 'classification_qualifier', 'context_id', 'proposed_role_template')] == [title, phrase, grade, ctx, template], ident + ': exact title/classification/context/template')
            check(p.get('record_guards') == guards and p.get('proposed_position_id') is None and p.get('applied') is False, ident + ': identity/currentness/apply guard')
            check(p.get('decision_status') == 'pending_user_review' and p.get('recommendation') == 'propose_description', ident + ': decision status')
            check(p.get('position_form') == 'organisational_job', ident + ': organisational job form')
            check(source in p.get('source_ids', []) and set(p.get('source_ids', [])) <= sources.keys(), ident + ': source membership')
            check(p.get('description_kind') == ('historical_retrospective_description' if ident == 'PS2' else 'advertised_description'), ident + ': evidence period/type')
        check(r['new_templates'] == [] and r['conditional_counts_if_all_approved'] == dict(new_descriptions=4, catalogue_descriptions=665, new_source_scoped_contexts=3, new_templates=0), 'conditional counts/templates')
        for v in universes.values():
            check(v['context_id'] in contexts and set(v['source_ids']) <= sources.keys(), 'universe: references')
            check(len(v['source_ids']) == 1, 'universe: one source edition')
            check(v['kind'] == 'publicly_enumerated_positions', 'universe: counting kind')
            check(v['national_denominator'] is False and v['institutional_completeness'] == 'unknown', 'universe: completeness')
            check(v['observed_on'] == '2026-10-11' and v['jurisdiction_id'] == 'AU' and v['scope_complete_transcription'] is True, 'universe: sample scope')
            check(v['expected_occurrences'] == sum(o['universe_id'] == v['id'] for o in occurrences.values()), 'universe: occurrence count')
            for dt in v['date_observations']:
                check(dt['source_id'] in v['source_ids'] and any(x['kind'] == dt['kind'] and x['value'] == dt['value'] for x in sources.get(dt['source_id'], {}).get('date_observations', [])), 'universe: date/source mismatch')
            check(v['source_publication_date'] == ('2008-10-10' if v['id'] == 'ps-u-opp' else None), 'universe: date is not position validity')
        for o in occurrences.values():
            v, p = universes.get(o['universe_id'], {}), proposals.get(o['proposal_id'], {})
            check(o['source_id'] in v.get('source_ids', []) and o['source_id'] in p.get('source_ids', []) and p.get('context_id') == v.get('context_id'), 'occurrence: source/context/proposal membership')
            check(bool(o['locator']), 'occurrence: missing locator')
            if o['disposition'] == 'duplicate':
                original = occurrences.get(o['duplicate_of'], {})
                check(original.get('disposition') == 'proposed_addition' and all(original.get(k) == o[k] for k in ('proposal_id', 'universe_id', 'source_id')), 'duplicate: must reference original for same proposal/universe/source')
                check(o['text'] == p.get('role_phrase'), 'duplicate: exact phrase')
            else:
                check(o['disposition'] == 'proposed_addition' and o['duplicate_of'] is None and o['text'] == p.get('title'), 'occurrence: exact proposed title')
        check(Counter(o['disposition'] for o in occurrences.values()) == {'proposed_addition': 4, 'duplicate': 3}, 'seven occurrence reconciliation')
        check(Counter(o['proposal_id'] for o in occurrences.values() if o['disposition'] == 'proposed_addition') == {x: 1 for x in proposals}, 'one primary occurrence per proposal')
        check(u['reconciliation'] == dict(selected_title_occurrences=7, proposed_additions=4, duplicates=3, reuse=0, defer=0, exclude=0, applied_additions=0), 'reconciliation totals')
        check(len(u['classification_observations']) == 3, 'qualifier count')
        check({(c['proposal_id'], c['label'], c['source_id']) for c in u['classification_observations']} == {('PS1', 'Adviser 3', 'ps-s01'), ('PS3', 'EOA', 'ps-s03'), ('PS4', 'EOB', 'ps-s04')}, 'qualifier: exact membership')
        for c in u['classification_observations']:
            p = proposals.get(c['proposal_id'], {})
            check(c['treatment'] == 'qualifier_only_no_additional_position' and c['label'] == p.get('classification_qualifier') and c['source_id'] in p.get('source_ids', []), 'classification: qualifier only')
        for gap in g['items']:
            check(set(gap.get('source_ids', [])) <= sources.keys(), 'gap: source reference')
        for att in src['unread_attachments']:
            check(att['source_id'] in sources and att['status'] == 'discovered_not_inspected', 'attachment: unverified')
        for key, n in (('prior_package_files', 431), ('canonical_files', 5), ('receipts', 28)):
            check(len(b[key]) == n and len({x['path'] for x in b[key]}) == n, 'baseline: exact unique ' + key)
        check(b['prior_receipt_errors'] == [] and b['recorded_receipt_references_checked'] == 403, 'baseline: receipt totals')
        if check_files:
            for key in ('prior_package_files', 'canonical_files', 'receipts'):
                for ref in b[key]:
                    hash_ref(ref, key)
                counts[key] = len(b[key])
            refs = 0
            for ref in b['receipts']:
                path = Path(root) / ref['path']
                try:
                    receipt = json.loads(path.read_text())
                    for item in receipt['files']:
                        if item['path'] != b['navigation_before']['path']:
                            hash_ref(item, 'receipt file')
                            refs += 1
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    errors.append('receipt: malformed or missing ' + str(exc))
            counts['receipt_file_references'] = refs
            check(refs == 403, 'receipt: checked reference total')
            base = r['base_catalogue']
            path = (Path(package) / base['path']).resolve()
            check(hashlib.sha256(path.read_bytes()).hexdigest() == base['sha256'], 'base catalogue: hash')
            catalogue = json.loads(path.read_text())
            check(base['descriptions'] == len(catalogue['positions']) == 661, 'base catalogue: count')
            templates = {t['id'] for t in catalogue['role_types'] if t['family_id'] == 'political_staff'}
            check(all(p['proposed_role_template'] in templates for p in proposals.values()), 'existing political-staff templates')
    except (KeyError, TypeError, ValueError, OSError, AttributeError, IndexError) as exc:
        errors.append('malformed or missing package data: ' + str(exc))
    return dict(ok=not errors, errors=errors, checks=counts)


def main():
    result = validate()
    print(json.dumps(result, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
