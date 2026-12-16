# NSW Chief offices: identifier investigation and endpoint options

3 November 2026. **No trustworthy external identifier for either office was established in this bounded search.** This is not a claim that no such identifiers exist. A narrow alternative is prepared for evaluation in [endpoint-policy-draft.json](endpoint-policy-draft.json); it is not adopted, implemented or applied.

## Findings

The authoritative ABN Lookup response identifies **LOCAL COURT OF NSW** as a State Government Entity under **68 199 215 208**. Its current-details response displays an extraction date of 3 November 2026 and last update of 20 May 2009. This is an entity-level referent, not a demonstrated identifier for the Chief Magistrate or Chief Judge office. No court-body reconciliation is proposed. The saved canonical export has no match for this ABN, which also does not authorize a new entity. [ABN Lookup current details](https://abr.business.gov.au/ABN/View/68199215208).

The separate history response displays an extraction date of **16 July 2025**, despite being observed in this session. Its broader trading-name entries and historical dates must not be presented as newly verified 2026 facts. Neither response supplies a distinct identifier for each office. [ABN Lookup historical details](https://abr.business.gov.au/AbnHistory/View?id=68199215208).

Legislative Act numbers, version URLs and section locators identify legal sources and passages. The inherited LCF1 evidence establishes a bounded office distinction, but does not establish those citations as an issuer-maintained office-identifier namespace. A section amended from an old to a new office is especially unsuitable as a timeless identity key. The catalogue key gpo-0318 is internal to MAW-AUS and provisional. Names, an occupant’s identity, a directory URL, the court’s ABN and an invented combination of those values cannot substitute for independent office identification.

An archives search returned `INDEX3100211`, but its page could not be read. Its referent, persistence and time coverage remain unknown; it is not accepted as an agency or office identifier. The judiciary-page open also failed without a reported HTTP status. The attempted 28 March 2026 Local Court Act HTML request returned **HTTP 403** and was not retried or approached through another route. Accepted historical research remains intact; this failed request adds no new legal evidence. The inherited JACS restriction was untouched.

## Search and temporal limits

The [source and candidate register](sources-and-candidates.json) and [search log](search-log.json) cover ten queries aimed at official judiciary, legislation, archives, government-directory and ABN sources, plus the public ABN detail/history reads. Search results outside the jurisdiction and generic identifiers for proceedings were discarded. Search-engine snippets are leads, not accepted office identifiers. No internal personnel system, login, private record, individual directory, outreach or broad crawl was used.

An acceptable identifier would need a verified issuer and namespace, an unambiguous office-level referent, temporal scope distinguishing the abolished office from the successor, stability/reassignment rules and conflict checks. This search did not satisfy those requirements for either endpoint. Sources are reference-only; no source bytes were archived, and precise remote retrieval timestamps were not supplied. Observation date, displayed extraction date and legal transition date remain distinct.

## Research-only alternative

The existing identity workflow permits reviewed entity creation but requires independently resolved external identifiers for relationship batches. The appointments exception demonstrates a bounded reviewed-endpoint approach, but applies only to its own 36 rows. It cannot authorize this case.

The draft offers **NSW-EP-B**: after separate adoption, permit exact reviewed mappings to two distinct immutable office IDs solely for the LCF1 Chief-office comparison and one candidate `SUCCEEDS` relation. The alternative **NSW-EP-A** retains the current identifier rule and leaves the edge unencoded until suitable identifiers are established. Both preserve the accepted research without application.

The proposed exception requires exact scope and evidence locks, separate endpoint adjudications, explicit court and jurisdiction distinctions, independent collision and type checks, scoped dates, claim-level anchors, immutable internal-ID allocation and truthful review attribution. It excludes aliases merging the two offices, other Chief Judges, deputy/acting classes, people, appointment events, a court-body import and broad transfers of functions. No internal decision key would be registered as a fabricated external identifier.

Current code confirms an implementation gap: pipeline preparation supplies a proposed canonical ID for entity candidates with external IDs; entity creation rejects a missing deterministic ID. The appointments application path verifies its own exact policy and staging locks. No reusable approval for this NSW pair follows. A future adopted exception would need a separately designed and tested preparation/application path, not invented input identifiers or edits to the appointments policy. This packet neither changes that code nor asserts implementation readiness.

The [decision record](decisions.json) accepts the bounded search result and the draft’s readiness **for evaluation only**, under delegated research authority. Policy adoption, endpoint decisions, exact-manifest approval and separate application confirmation remain distinct. No canonical IDs, aliases or external-ID rows have been allocated. The prior NSW-R1 catalogue proposal remains unchanged and unapplied.

## Outcome and continuation

The next decision is whether to retain NSW-EP-A or separately adopt/revise the exact NSW-EP-B policy draft. The analyst recommends evaluating B because the accepted legal comparison is stronger than the available identifiers; that recommendation is not adoption. If adoption is not authorized, keep the research ledger and stop. Do not repeat broad identifier searches without a new authoritative lead.

[Validation](verification.json) checks protected files, the inherited acceptance, candidate rejection boundaries, draft scope and review attribution. It does not certify identifier nonexistence, legal truth, live database state or policy implementation. Catalogue, canonical records, schemas, code, queues and all holds remain unchanged. No outreach, publication or deployment occurred.
