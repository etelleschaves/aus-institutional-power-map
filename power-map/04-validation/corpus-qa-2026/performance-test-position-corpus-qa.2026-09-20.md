# Reform-position corpus QA

**Generated:** 2026-09-20  
**Reform:** Strengthening the Annual Superannuation Performance Test — 2026 process  
**Automated status:** PASS  
**Human review:** PENDING

## Outcome

The audit evaluated 51 claims from 14 actors across 4 reform components and 57 claim-evidence links. 0 of 15 automated checks failed.

Automated success establishes structural and provenance consistency only. Component assignment, stance calibration and whether every encoded reason is fully supported remain human judgments.

## Automated checks

| Check | Status | Failures | Expectation |
| --- | --- | --- | --- |
| Every canonical claim is verified | PASS | 0 | All canonical claims in the analytical corpus have review_status=verified. |
| Position claims retain declared assertion semantics | PASS | 0 | A public position is encoded as declared, not observed influence or effect. |
| Every claim component belongs to the same reform | PASS | 0 | claim.reform_id equals reform_component.reform_id. |
| Every verified claim has precise evidence | PASS | 0 | At least one claim_evidence link exists for every claim. |
| Every evidence anchor belongs to the linked source | PASS | 0 | claim_evidence.evidence_source_id equals the anchor's evidence_source_id. |
| Every claim anchor has a locator, paraphrase and extracted text | PASS | 0 | Claim anchors are exact and independently inspectable. |
| Every position claim links to a submission event | PASS | 0 | Position claims identify the source event that carried the declaration. |
| Every claimant is a submitter in its linked event | PASS | 0 | event_participants links claimant and submission event with role=submitter or joint_submitter. |
| Every submission event is linked to the reform | PASS | 0 | event_reforms links the submission event to the claim reform. |
| Institutional claimants have a verified event-backed SUBMITS_TO relationship | PASS | 0 | Persistent institutional claimants have a verified claimant-to-reform edge based on the same event; a document-specific joint_policy_submission arrangement is represented by its joint_submitter event role instead. |
| Dated claims begin on their dated submission event | PASS | 0 | When both dates are known, claim.valid_from equals event.event_date. |
| No actor/component/source-context claim is double counted | PASS | 0 | At most one claim exists per claimant, component, submission event and claim kind. |
| Claim actors do not share authoritative identifiers | PASS | 0 | No external identifier resolves to multiple claim actors. |
| Every claim retains at least one non-empty declared reason | PASS | 0 | Claims preserve the source's stated rationale rather than stance alone. |
| Every superseded claim has a verified, same-reform successor | PASS | 0 | Superseded claims remain stored and link through an approved correction record to a separately identified verified successor. |

## Corpus distributions

### Stances

| Stance | Claims |
| --- | --- |
| conditional | 24 |
| opposes | 10 |
| supports | 17 |

### Components

| Component key | Claims |
| --- | --- |
| emerging_alternative_asset_benchmarks | 13 |
| externally_directed_product_coverage | 12 |
| risk_adjusted_returns | 13 |
| routine_benchmark_review | 13 |

### Claims per actor

| Actor | Claims |
| --- | --- |
| Actuaries Institute | 4 |
| Association of Superannuation Funds of Australia | 4 |
| Australian Investment Council | 2 |
| Australian Sustainable Finance Institute | 4 |
| AustralianSuper | 4 |
| CFA Society Australia | 4 |
| CPA Australia and CA ANZ joint 2026 performance-test position | 4 |
| Clean Energy Investor Group | 3 |
| Climate Capital Forum | 4 |
| National Seniors Australia | 2 |
| Responsible Investment Association Australasia | 4 |
| Retail Employees Superannuation Trust | 4 |
| Super Members Council of Australia | 4 |
| The Conexus Institute | 4 |

## Missing actor/component cells

There are 5 blank cells. Each means only that no component-level claim was encoded from the reviewed source.

| Actor | Component | Interpretation |
| --- | --- | --- |
| Clean Energy Investor Group | externally_directed_product_coverage | no encoded claim; not opposition or neutrality |
| Australian Investment Council | routine_benchmark_review | no encoded claim; not opposition or neutrality |
| Australian Investment Council | externally_directed_product_coverage | no encoded claim; not opposition or neutrality |
| National Seniors Australia | emerging_alternative_asset_benchmarks | no encoded claim; not opposition or neutrality |
| National Seniors Australia | risk_adjusted_returns | no encoded claim; not opposition or neutrality |

## Human stance/component calibration sample

The deterministic sample selects one claim for every observed stance within each component. A reviewer must inspect each cited source anchor without relying on the existing label.

| Claim ID | Actor | Component | Current stance | Anchor IDs |
| --- | --- | --- | --- | --- |
| clm-292768cf93b2538b809916de43d14a4a | AustralianSuper | emerging_alternative_asset_benchmarks | conditional | anc-03dd6cac1fd95ae0813b4cdb55cd5729 |
| clm-d8554eef17ea5643bd0ed85e2495d6e0 | CPA Australia and CA ANZ joint 2026 performance-test position | emerging_alternative_asset_benchmarks | opposes | anc-6c5c098958b359f2b0f248f06ab29018 |
| clm-1c5cdb4d5b8a5fdf9e4a26862e4dc659 | Climate Capital Forum | emerging_alternative_asset_benchmarks | supports | anc-e50e5974a0c85af28900135bf558390e |
| clm-13bb20e6683958c2b95d168e99096d35 | The Conexus Institute | risk_adjusted_returns | conditional | anc-f87a3ca099e050d696e6718f5bbb0124 |
| clm-07d8a525568459b5b18d9b583ced750b | Responsible Investment Association Australasia | risk_adjusted_returns | opposes | anc-1e2664d7e5d05bbd92f5ffa345aa754e |
| clm-5160d5b545e9545183564b49cab7c449 | National Seniors Australia | routine_benchmark_review | conditional | anc-c3fef6cc346c5287a2c8156c5186b7b2 |
| clm-064a0c38775b5a9091bc4055b45e0502 | CPA Australia and CA ANZ joint 2026 performance-test position | routine_benchmark_review | opposes | anc-87e9af39c4255c96b9a8a2b106808a51 |
| clm-61ee576347cf5bec9e73637d0db1fbd3 | Super Members Council of Australia | routine_benchmark_review | supports | anc-fde1e92354085e2ab7c91462281c8005 |
| clm-2d8d0c6021cb556eb7c8443dfb814317 | The Conexus Institute | externally_directed_product_coverage | conditional | anc-a062911fc8f25c73a6aa94963a37dd06 |
| clm-02ecc17d82035005a212158cf8da8be3 | CFA Society Australia | externally_directed_product_coverage | opposes | anc-a59a887052fc5851bf174f4e0099de25 |
| clm-26cebad4851d53e1b6c5d9141961d771 | Retail Employees Superannuation Trust | externally_directed_product_coverage | supports | anc-c6c749dd7d495073a37d082016de6723 |

## Remaining human gates

1. Independently encode the blind source packet without inspecting canonical claims.
2. Compare component presence, stance, claim granularity, reasons and evidence anchors.
3. Adjudicate material disagreements and update the glossary, policy or schema when necessary.
4. Do not mark the ontology-fidelity gate complete until the second coding and adjudication are recorded.

## Interpretation controls

- A missing actor/component cell means no claim was encoded from the reviewed source; it is not opposition, neutrality, or absence of a view.
- Automated checks do not decide whether stance wording or component assignment is substantively correct; the stratified sample requires human review.
- A submission or shared position does not establish coordination, adoption, implementation, or influence.
- A time-bounded joint_policy_submission arrangement is provenance for a jointly authored position, not a persistent institution; its joint_submitter event role replaces a redundant SUBMITS_TO edge.
- A corrected claim receives a new canonical ID; the predecessor and its evidence remain stored with superseded status and an auditable correction link.
