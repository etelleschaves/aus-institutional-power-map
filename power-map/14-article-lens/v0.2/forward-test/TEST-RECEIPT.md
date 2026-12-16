# Lens 0.2 bounded fresh-authoring test

Date: 20 October 2026. Author: Codex subagent `/root/lens_v02_forward_test`.
Result: the new parent-null packet validates; its isolated report matches the
provided renderer exactly. This is a usability test and author check, not an
independent content review or human approval.

## Artifacts

- [New envelope](sydney-metro-opening-2024-08-19-forward-lens02.json)
- [Generated report](sydney-metro-opening-2024-08-19-forward-report.md)
- This receipt.

Envelope ID: `sydney-metro-opening-2024-08-19-forward-lens02`.
Embedded case ID: `sydney-metro-opening-2024-08-19-forward`.
Content digest displayed by the renderer:
`50fc71fec38a762c14ff5e608b81143df7b7a4832d8dbab7b81e0b50afb414f8`.
This digest detects content changes; it is not a signature or review.

All research artifacts were created only in
`power-map/14-article-lens/v0.2/forward-test/`. Following the parent agent's
explicit request after the initial result, this agent also created
`v0.2/tests/test_forward_report.py` with three regression checks.
No existing example/pilot/forward-test packet or review was used as an answer
key. No original packet, main packet directory, generated reader data, functional
code, skill, inventory, canonical record or deployment was changed by this
agent. The parent agent corrected the report generator after the initial
findings; this agent regenerated only its own report. No contact was made with a
person or organisation.

## Fresh research performed

Read in full the repository skill, its 0.2 packet reference, the referenced 0.1
packet reference, and both JSON schemas. Used the preserved lookup helper and
read selected validator/renderer implementation to resolve an isolated rendering
route. No migration/preparation script or global reader build was run.

The supplied [opening-day release](https://www.nsw.gov.au/media-releases/historic-day-for-sydney-as-metro-comes-alive-under-city)
was accessible in full. Read the article body, displayed publication date and
release attribution. Its references to OCC staff warranted a single omitted
actor lead. A targeted search found the official
[2 July 2024 OCC article](https://www.sydneymetro.info/article/sydney-metro-operations-centre-doubles-size-support-city-services);
its full body identifies Metro Trains Sydney as operator and maintainer.
No alternate article was needed and no access failure occurred.

The search used `site.sydneymetro.info August 2024 Metro Trains Sydney operator opening`.
Only the two opened official article bodies support the packet. Other search
results were leads only, not cited support. Publication and retrieval dates
remain distinct; no capture establishes the historical contents of the live
pages. Source content dates are therefore unknown and artifacts are null.

The packet contains five claims, four selected entities, two sources, six
evidence anchors, two connections, one announced quantity, no calculations and
two explicit gaps. It treats the opening as attributed reporting, 445 weekday
services as an announcement, and the two operating/coordination accounts as
reported roles. It does not infer legal powers or opening-day performance.
Metro Trains Sydney is `external_documented`, not an exact resolution of every
unnamed staff member in the opening release.

The pinned inventory manifest hash was
`6f8275f7ccdc51e7621fd4ee3bdcbdb2e52489db6a3366288907ecab3d7fae85`.
Its canonical snapshot is dated 1 October 2026; its separate research spine
12 October 2026. Neither is a 2024 snapshot.

| Checked query | Actual result and disposition |
| --- | --- |
| `Sydney Metro` | No candidates; bounded no-match only. |
| `Transport for NSW` | Research body `/bodies/199`, `gpb-0200`, and secretary position `/positions/387`, `gpo-0388`. Inspected both records. Retained only the provisional NSW body as research-only; rejected the position as a different organisational layer. |
| `TfNSW` | No candidates. |
| `Metro Trains Sydney` | No candidates. |
| `MTS` | No candidates. |
| `M1 Northwest & Bankstown Line` | No candidates. |
| `M1` | No candidates. |

## Verification and actual commands

All commands ran from `.`. Packet and report
were written using `apply_patch`; the renderer printed its output to the tool
response, which was then passed to `apply_patch`.

Lookup commands executed, each successfully:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "Sydney Metro"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "Transport for NSW"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "Metro Trains Sydney"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "M1 Northwest & Bankstown Line"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "TfNSW"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "MTS"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "M1"
jq '.bodies[199], .positions[387]' power-map/13-government-positions/population-batch-23.2026-10-12/catalog.json
```

Explicit validation, successful on the first authoring attempt:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/lens_v02.py validate power-map/14-article-lens/v0.2/forward-test/sydney-metro-opening-2024-08-19-forward-lens02.json
```

Output: `{"ok": true, "packets": 1, "mode": "validate"}`.

Isolated renderer invocation, successful:

```sh
power-map/system/.venv/bin/python -B -c 'import runpy; from pathlib import Path; ns = runpy.run_path("power-map/14-article-lens/v0.2/tools/build_reader.py"); packet = ns["lens"].read_json(Path("power-map/14-article-lens/v0.2/forward-test/sydney-metro-opening-2024-08-19-forward-lens02.json")); errors = ns["lens"].validate_packet(packet); assert not errors, errors; print(ns["report"](packet))'
```

The report was inspected after saving and again after the parent agent's fixes.
The final saved report is 346 lines, including all envelope annotations and the
compatible case report (`wc -l` checked). The following read-only equality check
passed both before and after the report-generator changes:

```sh
power-map/system/.venv/bin/python -B -c 'import runpy; from pathlib import Path; ns = runpy.run_path("power-map/14-article-lens/v0.2/tools/build_reader.py"); packet = ns["lens"].read_json(Path("power-map/14-article-lens/v0.2/forward-test/sydney-metro-opening-2024-08-19-forward-lens02.json")); expected = ns["report"](packet); actual = Path("power-map/14-article-lens/v0.2/forward-test/sydney-metro-opening-2024-08-19-forward-report.md").read_text(); assert actual == expected, "rendered report mismatch"; print("isolated report matches renderer exactly")'
```

Output: `isolated report matches renderer exactly`.

The quantity command also succeeded:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/lens_v02.py quantities power-map/14-article-lens/v0.2/forward-test/sydney-metro-opening-2024-08-19-forward-lens02.json
```

Output: `{"ok": true, "packets": 1, "mode": "quantities", "results": []}`.
The empty results are expected: one printed quantity was preserved, but no
calculation was requested.

After the parent agent changed report wording/order, the same isolated renderer
command was rerun and its output replaced only this agent's report using
`apply_patch`. The packet content and its digest did not change. Three focused
regressions, using this actual new packet rather than a migrated example, passed:

```sh
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/14-article-lens/v0.2/tests -p test_forward_report.py -v
```

Output: `Ran 3 tests` / `OK`. These cover fresh-case validation with draft and
unreviewed boundaries, absence of migration-only preservation/review claims, and
situation/selected claims/evidence anchors appearing before annotations.

A final scoped status attempt used
`git status --short -- power-map/14-article-lens/v0.2/forward-test`; it returned
`fatal: not a git repository`. This did not affect explicit-path validation or
the report equality check. No Git-state verification is claimed.

## What worked

- A fresh case can be authored directly inside a parent-null envelope without
  a separate legacy packet. Explicit-path validation accepts the isolated test
  location and checks the unchanged pinned inventories.
- The contract accommodates a short article, a bounded omitted-actor addition,
  research-only identity, unknown exercise/content dates, an announcement
  quantity and honest gaps without inventing authority or negative findings.
- Discovery categories permit adding the operator as externally documented
  while declining to resolve all unnamed staff. Confidence remains separate
  from mode.
- Validation and quantity checks are read-only. Report generation can be used as
  a pure function for this isolated test without building the main reader.

## Gaps and ambiguous instructions observed

1. **Fresh-case report labels were inaccurate; fixed and confirmed.** Initially,
   with `parent: null` and draft/unreviewed statuses, the generated report said “research
   derivative,” “Original case bytes remain preserved,” “Derivative review,” and
   “Frozen 0.1 case and historical review.” It also refers to the case's “old
   review status.” These descriptions assume migration/history that this new
   case does not have. After the finding was reported, the parent agent changed
   the generator. The regenerated report now says it is a new research case
   without a parent, labels the review as Lens 0.2 review, and identifies a newly
   authored compatible case with no inherited review. Regression checks confirm
   the inaccurate migration-only claims are absent.

2. **The documented render command is not isolated.** The reference supports
   explicit packet paths for validation, but provides only a global
   `build_reader.py --write` path for rendering. The CLI takes no packet or
   destination argument. For this task's separate-output constraint, the
   callable `report(packet)` plus `apply_patch` was needed. A documented
   per-packet render route would make the normal new-case workflow concrete.
   This was a usability gap, not a validation blocker.

3. **Report order conflicted with the skill; fixed and confirmed.** The skill asks
   for the situation and institutional interpretation first. In the generated
   initial report, those claims began around line 141, after review metadata,
   annotations, connections, coverage, quantities and provenance. Even this
   five-claim case produced more than 300 lines. The parent agent added a
   situation section before review and annotations. The regenerated report
   includes both selected leading claims and their evidence anchors there;
   regression checks confirm their order. The complete compatible report still
   follows, so verbosity remains visible.

4. **Reader wording needed a scope caveat for isolated reports; root subsequently fixed it.** The initial generated
   text says the report and local reader use the same claims/annotations, but
   this test packet was intentionally never built into reader data. That is
   true of the shared rendering model, not proof that this case is visible in
   the current reader. The root changed the generator and this report to say
   that the reader uses the same fields **for cases included in its built
   bundle**. The final root checks verify deterministic report equality; this
   post-review wording change is not attributed to the forward-test reviewer.

5. **No bounded test should imply untested feature coverage.** This run did not
   test proposals, authority conditions, legal commencement/application dates,
   long-document enumeration, arithmetic comparisons, archived artifacts,
   local evidence, review digest invalidation or browser interaction. The
   review remains unreviewed and the embedded case remains draft.

The run closes the selected authoring test. The substantive performance and
legal-allocation questions remain open with reopening leads in the packet.
