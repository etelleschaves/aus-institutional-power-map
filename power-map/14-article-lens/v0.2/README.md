# Lens 0.2 — local research reader and evidence contracts

20 October 2026

Open [Article Lens](../../apps/article-lens/index.html). The reader is a buildless
HTML/JS application backed by three validated versioned research packets.
It does not analyse pasted URLs by itself, contact an API, run a database or
publish anything. The reusable institutional-article-lens skill guides assisted
research and now writes this version of the format.

## What was implemented

1. **Regression cases first.** Twenty-three named cases retain the corrections
   exposed by Grattan and the contrasting BBC/Regis cases, with explicit manual
   review obligations. These are case-specific guards, not a semantic truth engine.
2. **Meaning, time and provenance.** Proposals, announcements, conditional powers
   and actions have separate display modes; claim confidence remains independent.
   Dates can separately identify publication, announcement, decision, commencement,
   application and exercise. Conditions and jurisdiction are required for powers.
   Local archived files have literal paths and verified hashes. Bounded annotation
   reviews are bound to a content digest and cannot silently survive content edits.
3. **Dense-source coverage and arithmetic.** All 39 Grattan chapter-end bullets
   are enumerated across seven groups, each linked to a proposal and bounded checks.
   Nine selected quantity records preserve subject, unit, period, scenario and
   edition. Two deterministic calculations expose the percentage discrepancy and
   biomethane unit conversion without rewriting the printed source.
4. **A local reader from the same data.** The initial eight views cover the situation, claims,
   actors/connections, timeline, recommendations, quantity checks, open questions
   and provenance. Search, discovery and meaning filters, a conservative source-date
   filter and expandable evidence make the audit accessible without dropping limits.

### Institutional Reading follow-up — 20 October 2026

The reader now opens with a ninth view, **Institutional Reading**. For Grattan,
this displays the preserved study's central finding, section 1 (argument,
contestation and modelling limits), and all seven workstreams in section 2.
Full prose and all 39 citation occurrences are retained, with section navigation,
source integrity details and links to related claim dialogs. Related claims are
navigation context, not sentence-by-sentence verification or new approval.

At this first follow-up, BBC and Regis used saved claims and qualifications in
their original report groups. That initial claim-assembled presentation was
subsequently replaced by full authored studies, as described below.

The new `tools/institutional_reading.py` produces a read-only presentation
projection during the bundle build. Its Grattan input is hash-pinned and checked
for all requested sections/workstreams. Packets, original study and historical
review receipts are unchanged. The original release verification remains a
historical record, not an attestation of this subsequent UI change.

See the [bounded fidelity review](review/institutional-reading-review.json) and
[follow-up verification](review/institutional-reading-verification.json) for the
new change's checks and limits.

### Full BBC and Regis studies — subsequent follow-up, 20 October 2026

Both cases now open with full seven-section institutional readings. Each leads
with the central finding, explains what happened, distinguishes the actors and
their roles/actions, examines capabilities within the evidence, and closes with
unresolved questions and the research boundary. These are narrative syntheses,
not new canonical cases or silent rewrites of the existing packets.

- [BBC study](readings/bbc-openai-institutional-study.2026-10-20.md): incident and
  disclosure chronology; company, software and operational response; ministerial
  responsibility and review remit; differing official exposure accounts; later
  company evidence; what remains unknown.
- [Regis study](readings/regis-underground-institutional-study.2026-10-20.md):
  announcement versus production; board, executive, company and subsidiary;
  tenure versus permissions; historical regulators and limited DWER evidence;
  local/community actors and the absence of verified consent.

Targeted primary-source rereads are recorded in the adjacent author notes. BBC
retrieval and DWER direct-access limits remain explicit. Live-page rereading is
not historical archiving or a fresh forensic/approvals audit. The original review
does not confer approval on new prose; a
[separate bounded narrative review](review/bbc-regis-narrative-review.2026-10-20.json)
and [technical verification](review/bbc-regis-narrative-verification.2026-10-20.json)
record this follow-up's actual checks.

The [reading manifest](readings/manifest.json) pins the complete study files and
their ordered section/related-claim mapping. The builder fails on hash drift,
missing or extra main sections, or unresolved references. The existing eight
audit views and original reviewed packets remain unchanged; unknown future cases
retain a labelled claim-assembled fallback rather than fabricating an essay.

The original three cases remain byte-preserved. Each 0.2 envelope embeds the
unchanged case and pins the original file; source review is not borrowed to approve
new annotations. A separate bounded assistant reviewed the new layer against the
preserved research. Human approval remains false.

## Where things live

- [schema.json](schema.json): the strict annotation envelope.
- [packets](packets/): three versioned derivatives, not replacements.
- [regressions.json](regressions.json): prior-error cases and review obligations.
- [review/annotation-review.json](review/annotation-review.json): exact reviewed
  content hashes, scope, limitations and the resolved preparer path-safety finding.
- [preservation.json](preservation.json): frozen original inputs, sources and
  selected ontology/Atlas files. This is a scoped integrity baseline, not a backup.
- [reports](reports/): generated local reports from the same claims/annotations.
- [forward-test](forward-test/): isolated fresh-case skill test; not a fourth
  reviewed reader case or canonical admission.
- [release-verification.json](release-verification.json): final executed checks
  and browser-verification boundaries.
- [packet authoring reference](../skills/institutional-article-lens/references/packet-format-0.2.md):
  exact workflow for new cases and subsequent reviews.

## Reproduce the checks

From the MAW-AUS root:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/lens_v02.py validate
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/prepare_derivatives.py --check
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/build_reader.py --preservation
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/build_reader.py --check
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/14-article-lens/v0.2/tests -p 'test_*.py'
node --test power-map/apps/article-lens/reader.test.cjs
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/14-article-lens/tests -p 'test_*.py'
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py render --check
shasum -a 256 -c power-map/14-article-lens/preservation.sha256
```

The Node executable bundled with this desktop environment can be used if `node`
is not on PATH. The skill's quick validator needs a Python with PyYAML; the system
`/usr/bin/python3` has that dependency here, while the project venv does not.

`build_reader.py --write` regenerates only the dedicated reader bundle and new
reports, after validating all inputs. Check commands do not fetch sites or write
files. `prepare_derivatives.py --write` is a one-time release migration and refuses
existing destinations; it is not a new-article analyser.

Review hashes cover canonical JSON content excluding the outer review metadata.
They are change detectors, not digital signatures or proof that a paraphrase is
true. Exact archive and parent bytes are independently checked.

## Boundaries that still matter

- **No general truth checker.** The schema prevents certain structural promotions;
  arbitrary misleading prose still requires source review. Review receipts state
  what was actually checked, not blanket assurance.
- **No complete legal timeline.** Several dates remain unknown or general
  `reported_event` annotations. Future commencement is not present operation.
- **Not a historical web archive.** Two Grattan-source PDFs are archived; other
  URLs can change. The source-date filter hides later/unknown-dated substantive
  evidence but does not prove what was publicly knowable at the cutoff.
- **Local evidence is supplementary.** It can establish project presence/context
  and assist identity research, not replace substantive legal evidence. A fully
  local-document-backed substantive case format remains future work.
- **Discovery remains bounded.** The pinned canonical/spine lookup has not been
  expanded to all seed material and previous research. No-match is not absence.
- **Quantities are selective.** Only basic compatible percentage and TJ/PJ
  conversions are implemented. The gas model, underlying data, forecast comparisons
  and unresolved capacity/production distinctions were not reconstructed.
- **The reader is read-only.** It is not a scraper, automatic entity resolver,
  canonical graph, hosted service or MCP. No email/outreach feature is included.

## Sensible next increment

Use the reader with a real reader/reviewer and collect concrete comprehension
failures before widening the interface. Then expand **read-only discovery**
across seed material and prior research, keeping evidence layers and identity
ambiguity separate. Structured local substantive sources and richer legal
edition/applicability modelling should follow as explicit contract changes.

Canonical imports, identity merges, public hosting and MCP deployment remain
separate decisions. None was performed or authorised by this release.
