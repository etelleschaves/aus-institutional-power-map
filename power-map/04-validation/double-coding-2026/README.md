# Blind independent coding packet — 2026 performance-test positions

**Packet ID:** `performance-test-position-double-coding-2026-01`  
**Prepared:** 2026-09-17  
**Status:** Ready for an independent coder

## Purpose

This packet tests whether a second person, using the approved component definitions and assertion rules, independently reaches materially equivalent component-level encodings from primary-source submissions.

The exercise is deliberately blind. It does not include existing claim IDs, existing stance labels, existing evidence-anchor IDs, generated Obsidian notes, explorer data, source-package proposals or review decisions.

## Files to give the independent coder

1. `blind-assignment-manifest.json` — the four source documents, verified local files and the four approved reform components.
2. `SOURCE_FILES.md` — direct links to the four hash-verified local PDFs.
3. `CODER_INSTRUCTIONS.md` — the coding rules and definitions.
4. `coding-template.json` — the blank machine-readable response form.
5. `coding-worksheet.md` — an optional human-readable working sheet containing the same 16 assignment cells.

Do not give the coder the corpus QA report, canonical export, source-package JSON files, generated Obsidian notes, explorer data, or `adjudication-template.md` until their coding is locked.

## Handoff procedure

1. Ask the coder to confirm that they have not inspected the blocked materials listed in the manifest.
2. The coder reads each of the four PDFs in full and completes every document/component cell.
3. If a component is not substantively addressed, the coder records `addressed: false`, leaves `stance` null and gives a short exclusion reason. Silence is not neutrality or opposition.
4. The coder records exact PDF-page and section locators for every encoded claim and includes all pages needed to support every stated reason.
5. The coder locks and returns the completed template with their name and completion time.
6. Only then compare their work with the canonical corpus and complete `adjudication-template.md`.

## Selection rationale

The sample varies institutional form and source behavior:

- Actuaries Institute: professional body; addresses all four components.
- Association of Superannuation Funds of Australia: industry peak body; addresses all four components and uses multi-page reasoning.
- AustralianSuper: superannuation fund; addresses all four components and tests reuse of an existing canonical identity.
- National Seniors Australia: consumer organisation; does not address every component, testing whether the coder preserves silence as missingness.

These statements explain the methodological coverage of the sample, not the expected stance outcomes.

## Gate

The packet being ready does not complete the validation gate. The gate remains open until the second coding is returned, compared and adjudicated, with any material disagreement reflected in the glossary, policy, schema or canonical records.
