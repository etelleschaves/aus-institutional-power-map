# NSW Chief-office endpoint draft: governance assessment

3 November 2026. **Recommendation: revise NSW-EP-B before considering adoption.** A scoped reviewed-endpoint approach is defensible for evaluation, but the present draft is not adoption-ready or application-ready. NSW-EP-A remains the operative baseline. This assessment does not amend either policy, allocate identifiers, apply records or release holds.

The accepted LCF1 research supports distinct, related Chief offices across 28 March 2026. It does not itself resolve their canonical endpoints. An absence of usable external identifiers does not weaken that research conclusion; equally, a sound legal comparison cannot replace the missing identity controls. Existing appointments policy is a precedent for a narrow exception, not authorization for this pair.

## False-merge and duplicate risks

The proposed two-office scope, explicit successor-to-predecessor direction, evidence-bound adjudication and rejection of name-only matches fit existing governance. The exception must nevertheless enforce the **exact Local Court pair**, not merely compatible endpoint types. The generic SUCCEEDS vocabulary permits organisations as well as offices, so a court ABN could pass a broad type test in an inappropriate organisation-to-organisation assertion. District Court and Land and Environment Court Chief Judges are also offices with similar titles; type and jurisdiction alone do not discriminate them.

A shared officeholder, continued service, a reused provision locator or a changed heading must not merge predecessor and successor. Conversely, a new PDF hash or a revised label must not create a duplicate of a previously resolved office. The draft’s internal decision key needs explicit lifecycle, uniqueness and collision rules before implementation. A generated identifier is an output of a governed identity decision, not evidence that the decision is correct.

The database prevents a relationship whose subject equals its object, but that constraint catches only a self-edge after endpoint collapse. It does not prevent a wrong match to another court or detect two different IDs that actually duplicate one office. Matching existing entities is more consequential than proposing two new ones; the draft should split create and match paths with separate preconditions. Any apparent existing target must stop automatic creation and require exact adjudication. No merge is in scope.

## Time and evidence

The transition date, predecessor cessation, successor establishment, relationship validity, source publication and observation times need separate claims. The existing acceptance grants only the bounded transition comparison. Neither a null end date nor a schema-valid date pair establishes continuing validity. Do not silently set the predecessor’s last valid day to 27 March, use assent as commencement, or assume the succession relationship ends with the predecessor. Interval boundary conventions must be settled in a later exact proposal.

Each endpoint needs its own type, jurisdiction, institutional context, legal anchors, source edition and identity rationale; the relationship additionally needs anchors explaining the correspondence and succession. Prior source limitations must travel with those records. An analyst interpretation is not deterministic `derived` output, and research acceptance cannot automatically become canonical `verified` status. The generic relationship-create path writes `verified` and defaults some values; it cannot be invoked on a draft simply because the endpoints and schema pass.

Both inherited public reading copies remain available: **LCF-S1, 314,216 bytes**, and **LCF-S2, 126,173 bytes**, matching their recorded SHA-256 hashes. This was a read-only local check, not fresh legal or visual review and not archival. Original remote retrieval times, durable snapshot manifests and any required source-specific preservation assessment remain separate. No NSW or JACS remote request was made.

## Reversibility and audit

Before commitment, the proposed transaction/rollback and drift checks can prevent partial writes if correctly implemented and tested. After commitment, rollback is not an undo strategy. Other records may already depend on the offices or assertion. A future plan must enumerate dependants, preserve old evidence and receipts, record a new reviewed correction, and show what normal and historical queries return. Do not delete and recreate IDs or treat an untested backup restore as an available correction path.

The assertion policy’s detailed correction mechanism applies to reform-component claims; it is not automatically a tested office-identity or relationship correction workflow. The latter needs a scoped procedure. Retraction/supersession, endpoint remapping and any false-merge correction must be distinguished, with exact authorization and downstream checks. This is a release prerequisite proposed by this assessment, not an existing implemented feature.

Review attribution also needs an explicit design. The inspected database constraint permits resolution methods `exact_external_id`, `human_create`, `human_match` and `rejected`; generic creation records `human_create`. An assistant acting under delegated authority must not be represented as independent human review. Decide whether existing method semantics and actor/rationale fields can truthfully carry that decision, or whether a separately authorized design change is needed. This assessment neither renames methods nor declares a schema change necessary.

## Concrete evaluation

[assessment.json](assessment.json) ties eight findings to current governance and draft safeguards. [cases.json](cases.json) gives ten worked examples: other-court match, court ABN, predecessor-as-alias, corrected PDF duplicate, date leakage, endpoint-order reversal, explicit scoped candidate, live drift, post-commit error and review-attribution mismatch. Their expected dispositions are analytical acceptance criteria, **not executed implementation tests**. Even the acceptable candidate remains blocked from application until all gates are satisfied.

Under delegated authority, [the decisions](decisions.json) accept this assessment as research and recommend four revisions: exact-pair and separate create/match controls; immutable identity-key lifecycle and truthful attribution; explicit time/evidence claim design; and post-commit correction/dependency handling. The original draft remains unchanged and unadopted.

## Is a user decision needed now?

**No additional user decision is needed for research evaluation or read-only evidence preparation.** Existing delegation covers those actions, and this assessment is recorded accordingly. The present instruction expressly excludes adoption and implementation. To change the operative endpoint rule later requires a separate, materially different governance authorization for an exact reviewed policy; this packet cannot supply it. Exact identity/manifest approval and separate action-time application controls would still follow. Do not ask for an unready policy to be approved merely to continue research.

The next independent bounded task is an anchor-and-provenance readiness inventory for the **two available local PDFs only**: map the accepted endpoint/succession propositions to their exact pages, retain the prior visual-review limits, and inventory metadata needed for any later governed preservation. That can proceed without a new network request, policy adoption, IDs or archive writes. The 403 routes and held Queensland chain remain stopped.

[Verification](verification.json) checks the preservation baseline, input pins, draft immutability, cases and decision boundaries, plus the two local copy hashes. It does not validate legal truth, independent review, recovery capability or live database state. All catalogue/canonical/schema/code/queue records and holds remain unchanged.
