# Research contract checkpoint

4 October 2026

The next design step is prepared as a **draft noncanonical research contract**, with a local schema prototype, a deterministic transformation of the existing twelve trial examples, and source-hold investigations. RC1–RC6 are pending review. This is not full extraction, identity approval, a graph migration or a deployable application.

## Read first

1. [Research contract and proposed decisions](power-map/10-housing-planning/research-contract.2026-10-04/Research_contract.DRAFT.md)
2. [Row by row reviewer checklist](power-map/10-housing-planning/research-contract.2026-10-04/Reviewer_acceptance.DRAFT.md)
3. [Source hold findings and next actions](power-map/10-housing-planning/research-contract.2026-10-04/Source_hold_investigation.md)

## Executable draft

The [schema](power-map/10-housing-planning/research-contract.2026-10-04/schemas/research-packet.schema.DRAFT.v0.1.0.json) defines a common evidence envelope, local source and identity references, and eleven payload kinds. The [example packet](power-map/10-housing-planning/research-contract.2026-10-04/examples/research-packet.example.json) transforms the sealed trial without newly extracting source claims.

| Payload kind | Trial coverage |
| --- | --- |
| Decision observation | T01 conditional referral |
| Authority observation | T02 appointment and undated delegation |
| Legal timing observation | T03 recommendation versus execution |
| Provision comparison | T04 reported change, no completed version comparison |
| Participation item | T06 held resident item |
| Participation counts | T07 source-specific units, no people total |
| Request response | T05 and T08 distinct reported dispositions |
| Obligation observation | T09 register summary, no operative clause or performance |
| Date conflict | T10 preserved assertions, no selected winner |
| Spatial extent | T12 distinctions only, no geometry or equivalence |
| OCR provenance | T11 held scan, no fabricated derivative |

All twelve examples preserve their prior source hashes, locators, holds and interpretation limits: ten source-backed partial records and two blocked records. Source authorship, publication dates, operative clauses and other structured facts remain null where not explicitly established in the seed. A null does not mean the fact does not exist; it means this transformation has not established it.

One unresolved identity candidate links the existing actor key in T01, T05 and T08. Its label preserves the seed's local key, not a newly verified official name; its category, role and canonical mapping remain null. No resident or officeholder identity was created.

The draft is deliberately constrained to partial/blocked examples. Const-false controls prevent import, production extraction, new ontology approval and evidence overclaims. It does not yet support a general lifecycle for fully reviewed records, live research entry, arbitrary reference-only observations, real OCR results, conflict adjudication or canonical promotion. These need successor implementation after design approval and appropriately evidenced examples. A second case has not yet demonstrated cross-domain fitness; sector-neutral structure is a design aim, not a completed reuse test.

## Reproduce the offline checks

Validation passed: **61 contract tests and nine HTML-helper checks**. The whole-packet check verified the unchanged 17-file prior trial packet, six-file scope packet, four retained source snapshots, three frozen ontology inputs, all 46 follow-up dispositions, local links and restricted-file permissions. These are technical checks, not 70 verified research findings. Results are in the [compatibility receipt](power-map/10-housing-planning/research-contract.2026-10-04/compatibility-results.json) and [packet validation receipt](power-map/10-housing-planning/research-contract.2026-10-04/validation-results.json).

From the workspace root, use the existing project environment; no installation is needed:

```sh
power-map/system/.venv/bin/python -B power-map/10-housing-planning/research-contract.2026-10-04/tools/validate_research_packet.py
power-map/system/.venv/bin/python -B power-map/10-housing-planning/research-contract.2026-10-04/tools/test_research_contract.py
power-map/system/.venv/bin/python -B power-map/10-housing-planning/research-contract.2026-10-04/tools/inspect_html_drift.py --self-test
power-map/system/.venv/bin/python -B power-map/10-housing-planning/research-contract.2026-10-04/tools/validate_review_packet.py
```

The first command verifies the sealed input packets, source hashes and exact seed transformation. The second checks positive and negative contract behavior. The third tests HTML normalization and redirect refusal offline; it does not fetch pages. The fourth reconciles the complete review packet. These commands print results without changing receipts. The test script's separate `--write-receipt` option is refused after sealing. The HTML helper's separate `--fetch` option performs bounded public reads and must not be mistaken for an archival or rights-clearing action. Do not overwrite sealed receipts when rerunning checks.

## Evidence and authority boundary

Source capture remains unchanged: five references retained as four snapshots; 34 rights holds, five acquisition-method holds and two drift holds. Today's investigations are linked follow-ups, not new capture receipts. All 46 references have a disposition and next action in the [follow-up register](power-map/10-housing-planning/research-contract.2026-10-04/source-hold-followup.json).

The next requested decision is RC1–RC6 design review, with any exceptions made explicit. Approval would settle the local research approach and permit the next bounded trial work under the approved source rules; it would not close H1–H6, authorize full extraction or apply canonical records. Existing sealed packets, ontology, database and apps remain unchanged. MCP remains paused.

The writing workflow made source observations, design recommendations and approval boundaries explicit. The documents were checked as repository Markdown; no dedicated rendered-layout certification is claimed.
