# Research contract activation checkpoint

4 October 2026

RC1–RC6 are approved. The approval adopts the separate local research contract and authorizes bounded, rights-resolved source acquisition and example completion. It does not approve full extraction, canonical import, ontology changes, application release or MCP deployment. The exact approval and sealed contract hash are in [approval-receipt.json](approval-receipt.json).

This checkpoint advances the source work rather than reopening the design decisions. It retains new restricted copies of two previously changing HTML pages, reviews those exact bytes, and supplements the exhibition-date example with four separately located assertions. The source review was performed by the assistant, not an independent human reviewer.

## What changed

X12, the department's Waterloo South page, now has an accepted restricted baseline. Its historical section is kept distinct from the later 2026 proposal. X14, the Planning Portal page for PP-2021-3265, also has an accepted restricted baseline. All 119 document links match the sealed inventory: 32 selected and 87 unselected. None of those linked documents was downloaded by this capture step.

The new single-fetch helper derives metadata from the same bytes it retains. A separate acceptance receipt binds the subsequent source review to the original hash. It never refetches during acceptance, executes scripts, follows links or treats normalized-text equality as proof of semantic equivalence. Originals remain in the restricted evidence area with 0700 directories and 0600 files, outside application assets.

The first X14 attempt exposed an overly narrow hostname-only link check. The sealed inventory includes one approved Planning Portal document URL as well as 118 S3 URLs. The check was corrected before any X14 source was retained, and the failed attempt is recorded in [acquisition-attempt-notes.json](acquisition-attempt-notes.json). The later accepted copy stands on its own hash; no comparison to the unretained response is claimed.

## What the new evidence says

The X12 historical narrative reports an exhibition closing date of 29 April 2022. Within the single X14 snapshot, the historical narrative and the field labelled Previous exhibition dates also report 29 April, while Exhibition Start-End Date reports 30 April. The four assertions are recorded separately in [model-supplement.json](model-supplement.json), with exact original hashes and locators.

This is stronger evidence of the discrepancy, not a resolution of it. Multiple fields on one page are not independent corroboration. A page retrieved in October 2026 does not establish its wording in 2022. The original exhibition notice and held City comparators still need permissible acquisition and review. H2 remains open, and no date has been selected as the winner.

The supplement is deliberately separate from the approved, seed-bound draft schema. It does not overwrite the twelve original trial records or claim to pass as a new instance of that strict seed demonstration. Those records remain ten partial and two blocked; the T10 supplement is also partial. No resident identities, inferred attributes or staff-contact profiles were created.

## Boundaries and remaining work

The current disposition overlay advances the archive from five to seven source references, with six distinct originals because W12 and W115 share identical bytes. The 34 rights holds and five City acquisition-method holds remain. The two earlier HTML drift holds remain historical facts, even though new baselines are now usable. The unretained old responses cannot be reconstructed or explained by these new copies.

W75 received a fresh, capped in-memory text inspection of all five pages by the primary assistant. Its hash matches the prior preflight. The final page identifies State/Department ownership and points to a copyright-policy URL, but does not spell out a licence. No W75 original was retained and no provision assertions were added: the cited policy's applicability still needs resolution. The [follow-up receipt](w75-rights-followup.json) advances inspection progress beyond the delegated incomplete check without claiming visual review or rights clearance.

X01 remains held. No completed follow-up of the official legislation copyright terms is asserted in this checkpoint; the earlier sealed rights investigation remains the completed basis. The [legislation review status](legislation-rights-review.json) records the remaining check without turning an incomplete research attempt into permission.

H1–H6 remain open. The highest-value next evidence work is the original legal instrument and exhibited provisions, followed by a rights-resolved operative planning-agreement example. Resident segmentation and actual-source OCR remain gated; the prior synthetic OCR check is not actual-document verification. Automated City retrieval remains prohibited under the recorded access-method decision. User-supplied manual copies would still need a rights and privacy check.

The research contract is applicable beyond housing, including regulators, charities, public agencies, representative bodies and other institutions in the wider Australian institutional power map. This small historical case tests the distinctions; it does not redefine the project around Waterloo or superannuation.

## Audit and verification

Read [baseline-review.json](baseline-review.json) for acceptance limits and [source-dispositions.json](source-dispositions.json) for the current 46-source overlay. The three predecessor locks and their 40 files are verified without alteration. [validation-results.json](validation-results.json) records snapshot, permission, manifest, reference and boundary checks. These are technical checks, not legal or factual certification.

Fourteen new offline unit tests pass, as do the 61 predecessor contract tests and nine HTML-helper checks. A delegated assistant review identified two capture-helper hardening changes, both applied and tested: rejecting unsafe existing manifests before reading them and rejecting dangling seal symlinks. [Review and test results](review-and-test-results.json) records the limits. The final tool version includes these post-capture hardening changes; no acquisition-time code hash is retroactively invented.

Run the new checkpoint validator without network or writes:

```sh
power-map/system/.venv/bin/python -B power-map/10-housing-planning/contract-activation.2026-10-04/tools/validate_activation.py
```

The former contract and status files remain sealed, including their historical pending-approval labels. This checkpoint and its approval receipt supersede those labels; no approved basis was rewritten. Database, ontology, application and MCP state are unchanged.
