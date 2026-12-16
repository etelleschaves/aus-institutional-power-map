# 2026 performance-test submission-position pilot — 14 September 2026

## Outcome

The component-position layer is operational in the canonical PostgreSQL store. Four reform components, five public institutional submissions and 18 verified claims are live. Every claim has one page-specific evidence anchor and one submission event; all 260 project review items are accepted and none remain open.

The full canonical store now contains 132 entities, 14 events, 96 relationships and 215 evidence anchors. The submission increment is five actor entities or arrangements, five submission events, four `SUBMITS_TO` relationships and 18 component claims.

## Pilot boundary

This is a deliberately diverse, illustrative pilot, not a census of every submission received by Treasury. It includes:

- Super Members Council of Australia — industry/member peak;
- Actuaries Institute — professional expertise;
- Climate Capital Forum — investment and climate advocacy;
- National Seniors Australia — consumer and older-Australians advocacy;
- CPA Australia and Chartered Accountants Australia and New Zealand — one jointly authored, time-bounded position.

The pilot uses public copies hosted by the submitting organisations. The Treasury consultation page is the authoritative source for the reform scope and consultation window, but it did not provide a complete public submission set when the pilot was assembled. Absence from this pilot therefore says nothing about whether an actor submitted privately or was influential.

## Position pattern

| Reform component | Claims | Supports | Conditional | Opposes | Reading |
|---|---:|---:|---:|---:|---|
| Emerging and alternative asset benchmarks | 4 | 1 | 2 | 1 | CCF pushes for a larger emerging-asset pathway; SMC and the Actuaries Institute add safeguards or limits; the CPA/CA ANZ position rejects incremental prescribed-benchmark repair. |
| Risk-adjusted returns | 4 | 0 | 2 | 2 | This is the sharpest design divide. The Actuaries Institute conditionally prefers an SRP if one metric remains; SMC accepts it only inside a multi-metric framework; CCF and CPA/CA ANZ reject the proposed approach for different reasons. |
| Routine benchmark review | 5 | 2 | 2 | 1 | Every pilot actor addresses review. Support is broad but not uniform: frequency, scope and whether review can solve structural design problems remain contested. |
| Externally directed product coverage | 5 | 1 | 4 | 0 | No pilot claim is an unqualified rejection. The central disagreement is sequencing and design: immediate extension, careful phased extension, defer-until-redesign, or prioritise retirement products first. |

The aggregate has four supportive, ten conditional and four opposing claims. That is not a vote count and should not be used as one: sources were selected for design coverage, actors have different constituencies, and a joint paper is represented once.

## What the architecture now enables

- actor-by-component matrices without erasing conditions;
- retrieval from a stance cell to the exact claim, reasons, event and PDF page;
- later time-series comparison when actors revise positions;
- derived clustering by shared positions, with explicit warnings that similarity is not coordination;
- MCP/API tools such as `get_reform_components`, `get_actor_positions`, `compare_actor_positions` and `trace_claim_evidence` over stable canonical IDs.

## Governed batch path

1. Add one Tier 2 catalog record for the organisation-hosted submission.
2. Download the public PDF and pin its SHA-256.
3. Create a package containing actor, submission event, optional `SUBMITS_TO` relationship and component claims.
4. Give every proposal one PDF page locator, required extraction terms and a paraphrase.
5. Ingest with `policy_document` adapter version `0.2.0`; hash or text drift fails closed.
6. Build and apply approved review batches in dependency order: `entity`, `event`, `relationship`, `claim`.
7. Require zero open reviews and one evidence link per verified claim before export.

`submission-position-pilot.v0.1.0.json` is the machine-readable batch index. It records package paths, immutable source hashes, expected record counts, dependency order and the explicit non-completeness boundary. Adding a new source to a later batch should require these same fields.

The next scale step should automate package drafting and validation, not auto-approve semantic interpretations. Human review remains the publication gate for stance, component assignment and reasons.
