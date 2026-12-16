# Australian Institutional Atlas local prototype

20 October 2026 · Version 0.1

Open [index.html](index.html) in a desktop browser. The atlas is a self-contained, read-only introduction to the ontology and one bounded institutional example. It needs no installation, running server, database, account or internet connection. External source websites require internet access only if you deliberately follow their links.

Start with **Take a tour** for a five-stop introduction. Use **Present** to hide the index and enlarge the map, and the appearance button to switch between light and dark. These are session-only display choices; reloading restores the default view.

## Three separate views

- **The model** contains the nine canonical entity types and all 34 predicates from the pinned vocabulary. Selecting a type shows its allowed relationships; selecting a relationship shows its exact definition and permitted endpoint types. The arrows represent schema possibilities, not observed institutional facts. Events, claims and source documents remain distinct record kinds.
- **APRA neighbourhood** contains 11 canonical entities and 12 relationships from the existing frozen APRA profile: two historical reform relationships and ten procurement relationships. The historical and procurement lenses filter this included population. Neither inclusion nor proximity establishes influence or a causal connection between the reform and the contracts.
- **Research frontier** shows government-spine coverage and acceptance summaries only: 675 descriptions, 33 distinct accepted research decisions and eleven retained spine holds. These are different counting units, not additional canonical entities or completed authority chains. This prototype does not browse every spine row or integrate the recent authority findings.

The ontology release is **v0.3.0**; the controlled vocabulary file has its own **v0.2.0** version. Canonical example evidence is frozen at **1 October 2026**. Government-spine counts come from the **12 October catalogue**, with the five selected acceptance cohorts through **15 October**.

## Read the story behind the example

In **APRA neighbourhood**, the **What happened in 2021?** panel explains the superannuation performance test in ordinary language. Expand **Read the story & meet the players** for the formal responsibilities, selected consultation requests, first published results, later communications follow-up and eight player cards.

Every paragraph and player card has evidence buttons. These open the relevant passage and source details in the inspector; **Back to the story** returns keyboard focus to the originating button. The reader distinguishes existing canonical event evidence from the frozen, noncanonical decision case dated 5 October 2026. Its full case data, source metadata, original review statuses and date precision are preserved. A document date is not a submission receipt date, and ASIC's 2022 report is retrospective rather than evidence available at the August 2021 cutoff.

The account covers selected actors and findings, not every participant or the whole reform. Comparing a request with an enacted rule does not establish influence. Trustees subject to legal duties remain distinct from the aggregate trustee group in ASIC's later review. These explanatory references add no graph nodes or relationships.

The procurement lens has its own short context panel and does not attribute contracts to the reform. Its **Read the 2021 reform story** shortcut clears the search and selects the historical lens. Search filters graph records, not the explanatory story. The story starts collapsed after a view reset or reload.

## Explore and inspect

Select a node in the map or index. Select a relationship below the map to inspect its exact assertion, original ID, dates, review state and supporting source anchors. The relationship list provides a keyboard-accessible alternative to clicking map lines. Parallel relationships are retained separately: clicking their shared map line opens the destination's list of connections rather than choosing one notice silently.

Search is confined to the current view. In the APRA view it searches the relationship's own notice fields and endpoint labels, not unrelated evidence attached to a supplier. A notice ID such as `CN4193553` therefore finds that notice alone. Search and the relationship lens are intersected. Reset view restores the included population.

Use the zoom controls and drag empty map space to pan. **Fit** restores the default scale and position. Display positions are stable across APRA filters and have no power-ranking meaning. Long map labels are shortened visually to three lines; their full names remain available through the accessible label, hover and inspector.

The APRA overview also offers two separate historical event records and the **Executive Board context**. The Board is not drawn as an inferred canonical parent edge. Its original review context remains inspectable without transferring the organisation's powers or contracts to its members.

Each evidence disclosure preserves the original locator, paraphrase, publication and retrieval dates, source status and source review state. Assertion review and source review are separate. Original records and complete source metadata are available in expandable sections; null dates are displayed as “Not recorded”.

For procurement, contract dates are not notice publication dates and reported value is not expenditure. For historical relationships, a null end date is not proof of current validity. The empty APRA position section refers only to the selected 2026 corpus.

## Offline and preservation boundaries

The page embeds all data, JavaScript and CSS. It uses system fonts and makes no automatic network requests. Content security policy hashes restrict executable scripts and styles; connections, external assets and form submission are disabled. No browser storage, analytics, live API, AI service or MCP connection is used. Source URLs are accepted only as non-credentialed HTTPS links and open with no referrer when deliberately followed.

Changes are confined to the `institutional-atlas` application directory. The original ontology, canonical records, APRA profile, frozen decision case, catalogue, acceptance ledgers, holds and older applications are unchanged. No source acquisition, new identity decision, research admission, email, hosted registration or deployment is part of this prototype.

The whole `index.html` can be copied to another local folder and still run. The companion source files, data and build records are useful for maintenance but are not fetched by the page.

## Reproduce and verify

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python -B power-map/apps/institutional-atlas/tools/build_data.py --check
power-map/system/.venv/bin/python -B power-map/apps/institutional-atlas/tools/build_atlas.py --check
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/apps/institutional-atlas/tests -p 'test_*.py' -v
node --test power-map/apps/institutional-atlas/tests/core.test.cjs
```

Both builders check without writing by default. The data builder verifies pinned source hashes and exact population boundaries. Explicit `--write` regenerates only its named output. The app builder embeds that checked payload, computes CSP hashes and writes `index.html` and `build-verification.json`. Symlink targets are rejected; individual replacements are atomic, not a multi-file transaction.

The [build record](build-verification.json) binds the result to source and asset hashes. The [initial verification record](verification.json) retains the original prototype's hashes and checks. The [narrative verification record](narrative-verification.json) records the updated bundle: 61 passing Python tests, 42 passing JavaScript tests and assistant-operated checks of all 29 story citations, return focus, view transitions and responsive layouts. Browser QA used a temporary loopback-only preview of the identical self-contained HTML, including desktop and 320-pixel layouts. Direct `file:` browser launch and a genuinely independent friend/coworker usability trial were not part of that QA.

## Later work

This first prototype intentionally stops before a general canonical graph browser, row-level government-spine exploration, date replay, saved viewpoints or multi-institution comparisons. The immediate usability question is whether an uncoached visitor can distinguish a schema possibility, a documented relationship and a research finding—and trace one assertion to its source.

The larger research programme, outstanding evidence gaps and dormant MCP remain separate work.
