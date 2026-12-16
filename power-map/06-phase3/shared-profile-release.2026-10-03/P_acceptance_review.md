# P acceptance — shared APRA/ACCC renderer

**Date:** 3 October 2026  
**Reviewer codename:** P  
**Actual actor:** assistant  
**Independent human sign-off:** no  
**Disposition:** accepted for the approved two-adapter local scope; zero blocking findings

## Authority and review basis

The [successor authorization](../shared-profile-approval.2026-10-03.json) records the user's “yes let's do it” against the bounded shared-renderer recommendation. This review verifies implementation against the two accepted frozen pilots. It is not new source research, independent recoding, a coworker signature or approval to alter canonical data.

The application has one renderer, one evidence component implementation and one selector, with explicit APRA and ACCC adapter metadata. Each complete source payload is preserved inside the shared envelope. The prior app implementations, source data, approvals, sealed packets and their archived documentation are unchanged. Only current roadmap/navigation receives a successor update.

## Structural and semantic parity

The [machine-readable parity report](../../apps/institutional-profiles/semantic-parity.json) contains empty structural and semantic diffs for both complete payloads, with exact original hashes reproduced after canonical JSON encoding. This compares every field, not just aggregate counts: identifiers, relationships, event roles, source cells, declared terms, record/source statuses, caveats, evidence anchors, hashes, note paths and exclusions.

| Profile | Source model SHA-256 | Historical relationships / events | Notices / relationships | Reviewed separate-body rows | Local holds excluded |
| --- | --- | --- | --- | --- | --- |
| APRA | `65c46bac03d783408372f93c2fb203e835eeb6926a6462e51610a1ec5ebdce55` | 2 / 2 | 10 / 10 | 4 | 0 |
| ACCC | `ca93fb8c22a87af12e157e263dcf71f23453d5db891f6dc9f4a68a0d6cf33714` | 0 / 0 | 18 / 18 | 13 | 2 |

APRA retains its 2021 historical context without implying a 2026 stance. ACCC retains the bounded empty reform section. Both selected-2026-position sections remain empty and explicitly corpus-relative. Organisation/body review context remains distinct from canonical relationships. ACCC's one Chair, two Deputy Chairs, four Commissioners and six Associate members keep their exact roles; no full commissioner powers are inferred for associates.

Schema validation uses the original strict source schemas registered locally, plus a strict two-adapter envelope. Full-payload hash validation rejects changes that may remain schema-shaped, including a role rewritten from Associate member to Commissioner, changed contract values/dates or altered source registration status.

## Row-by-row browser review

The [accepted browser ledger](browser-accepted/browser-acceptance.json) separately enumerates **every one of APRA's ten notices/four appointment rows and ACCC's eighteen notices/thirteen appointment rows**, with canonical backing IDs and a passing result for each. No rows are represented only by a sampled check.

For every notice, the test checked its ID, exact contracting-organisation and supplier IDs, displayed supplier, reported AUD value, start/end dates and expenditure warning. It expanded and reconciled notice-event, contractual-relationship and supplier-identity evidence independently.

For every appointment, it checked the original four source cells, exact reviewed role, declared dates, review assessment and research rationale, exact appointment-note target, and independent person/event/membership evidence. The separate body identity and organisation identity evidence were also inspected. APRA's two historical relationships and two event participations were checked individually; its target-entity note paths and null-end caveats remain intact.

The ACCC held rows `arow-30d0e2337d2d5c15b7ab49e85289a9b8` and `arow-5d3f0663467a5c57a0c04e0536e932ca` appear only as excluded source-row IDs. They have no accepted appointment cards, calculated terms or inherited canonical memberships. Switching to APRA clears that local hold list and explains that APRA has no held rows for its selected body, while retaining global exclusions.

The accepted run checked **737 evidence-card renderings**: 352 for APRA and 385 for ACCC. Each check reconciles record/anchor/source IDs, source URL, locator, source registration and capture status, retrieval/publication values and archived content hash or explicit absence. This is not a count of unique sources and does not mean those external URLs were refetched. **136 unique inspected canonical-note targets** were checked for exact links and local existence across the two selections; shared targets are counted once.

## Switching, accessibility and errors

Fifteen browser scenario groups passed: six per institution and three shared-state groups. Tests covered search, clear and no-match states, keyboard notice/card focus, exact counts and inclusion rules, 1440px desktop plus 375px/320px layouts, repeated APRA↔ACCC switching, cleared filters/selected notices/expanded row details, removal of old historical cards and hold lists, and absence of duplicate cards.

The explicit ACCC entry URL works. An unsupported institution hides the profile, shows an error, and recovers through the selector. Native keyboard type-ahead selects ACCC and updates the displayed organisation. Selection does not persist a preference or rewrite the entry URL. Final desktop, historical-context and mobile captures were visually inspected; no layout blocker was found.

Two test-harness assumptions were corrected before acceptance: the first switching count selected nested evidence articles as well as relationship cards; the second used an arrow-key sequence that did not change the native Chrome select in this environment. The test now counts `article.record-card` and uses independently verified keyboard type-ahead. No application changes were needed for these two corrections. Earlier screenshots remain under `browser/` and `browser-final/`; only `browser-accepted/` contains the accepted completed ledger.

## Regression and preservation

- [Full regression](test-verification.json): **260 Python tests**, PostgreSQL enabled on isolated `maw_aus_phase1_verify`, zero skips; **32 JavaScript tests**. New shared-renderer coverage adds 16 Python and eight JavaScript tests.
- The old APRA and ACCC builders were also run with `--check` and reproduced their original artifacts unchanged.
- Deterministic shared-envelope generation passes. The builder verifies both prior sealed packets and all their non-navigation working files. The release check additionally preserves all **3,285 baseline-protected files**.
- Zero JavaScript errors and zero automatic HTTP requests were observed in the accepted browser run. No canonical database connection or write was used; database testing was confined to the isolated verification database.
- Six global appointment holds (18 open review items), two vacancies and eleven procurement source/review items remain unchanged: all 29 review items remain open. No identity merge, parent edge, source acquisition, new population or held-record release occurred.

## Residual scope

The shared presentation pattern is implemented for two reviewed Commonwealth-regulator adapters. It is not a universal institution engine, full Phase 4 research workbench or approval for additional entities, live sources, combined totals, causal/temporal paths, dossiers or publication. Hosted registration, HTTP deployment and MCP activation remain paused. There are no blocking findings within this bounded release.
