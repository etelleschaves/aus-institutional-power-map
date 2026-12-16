"""Render bounded source registers to stdout, or compare saved Markdown."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')


def table(headings, rows):
    return '\n'.join(['| ' + ' | '.join(headings) + ' |', '| ' + ' | '.join(['---'] * len(headings)) + ' |'] + [
        '| ' + ' | '.join(cell(v) for v in row) + ' |' for row in rows])


def build():
    s, h = read('shadow-research.json'), read('house-contexts.json')
    shadow = '# Shadow portfolio title register\n\n7 October 2026 · Local research, unreviewed\n\n'
    shadow += ('This register reconciles all 89 rendered Title-column label occurrences in the '
               '[February announcement](https://www.liberal.org.au/2026/02/17/shadow-ministerial-arrangements). '
               'It admits 42 source-described roles, excludes 36 category occurrences, defers seven wording variants '
               'and one tier ambiguity, and links three exact repetitions to their first disposition. '
               'These are label occurrences, not 89 offices or people.\n\n'
               'The page carries 17 February 2026 as its publication date; its observed HTML is not an authenticated '
               'February establishment snapshot. The [March announcement](https://www.liberal.org.au/2026/03/16/appointments-to-shadow-ministry) '
               'supplies later counterevidence to currency, not a replacement complete roster. No October currentness, '
               'holder, executive power or continuity decision is inferred.\n\n'
               'The [research record](shadow-research.json) contains all 59 selected prose-role occurrences, '
               'source locators, reasons and context evidence. Admitted records are in the [catalogue](catalog.json).\n\n'
               '## Complete table reconciliation\n\n')
    shadow += table(['Label ordinal', 'Exact title', 'Disposition', 'Position or duplicate'], (
        [r['rendered_title_label_ordinal'],r['title'],r['disposition'],r['position_id'] or r['duplicate_of'] or '—']
        for r in s['table_occurrences']))
    shadow += '\n\n## Unresolved wording groups\n\n'
    shadow += table(['Table wording', 'Prose wording', 'Issue'], (
        ['; '.join(r['table_titles']),'; '.join(r['prose_titles']),r['issue']] for r in s['variant_groups']))
    shadow += ('\n\nShadow Assistant Treasurer remains a separate classification question. '
               'Assisting is not treated as Assistant. Compound portfolio labels remain intact. '
               'Excluded categories are outside this narrow template, not findings of nonexistence.\n')
    house = ('# House membership context register\n\n7 October 2026 · Historical 2025 source universe · Provisional derived descriptions\n\n'
             'The [AEC certified-list statistics](https://www.aec.gov.au/Enrolling_to_vote/Enrolment_stats/national/2025-fe.htm) '
             'and [2025 divisional-results table](https://results.aec.gov.au/31496/Website/HouseDivisionalResults-31496.htm) '
             'contain matching State and Division pairs for all 150 rows after casefold-only comparison. '
             'The primary table uses uppercase labels; both spellings remain in the [research record](house-research.json). '
             'Only names and reporting groups are retained, not electors, people, parties or results.\n\n'
             'Member for wording below is an analyst-generated description, not an exact title quoted from the AEC. '
             'All descriptions link to the existing House context, with separate geographic and election references. '
             'They are held in a [typed sidecar](house-contexts.json), not counted as 150 newly admitted catalogue offices.\n\n'
             'The existing House aggregate is unchanged. Its descriptive decomposition is non-additive: never add '
             'the aggregate to these components when counting seats or people. Source-row numbers are locators, '
             'not external division codes. Reporting groups do not establish territorial containment.\n\n')
    memberships = {r['id']:r for r in h['membership_descriptions']}
    for group, count in h['source_universe']['counts_by_reporting_group'].items():
        house += f'## {group}\n\n{count} historical source labels.\n\n'
        house += table(['Primary division label','Derived description','Primary row','Cross-check row'], (
            [r['primary_exact_label'],memberships[r['membership_description_id']]['description'],r['primary_row'],r['cross_check_row']]
            for r in h['reconciliation'] if r['reporting_group']==group)) + '\n\n'
    house += ('## Identity boundary\n\nNo geographic boundaries, official division codes, numbered Parliament, '
              'territory attachments or permanent seat identity are asserted. A new election does not automatically '
              'create a new office; a matching division name does not establish continuity. Individual reviews '
              'remain necessary. Senate, wards and multi-member districts are outside this pilot.\n')
    return {'Shadow_register.md': shadow, 'House_register.md': house}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--file', choices=['Shadow_register.md','House_register.md'])
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    docs = build()
    if a.check:
        failures = [n for n, text in docs.items() if not (HERE/n).exists() or (HERE/n).read_text()!=text]
        print(json.dumps({'ok':not failures,'documents':len(docs),'mismatches':failures}))
        raise SystemExit(bool(failures))
    if not a.file: p.error('--file or --check required')
    print(docs[a.file], end='')
