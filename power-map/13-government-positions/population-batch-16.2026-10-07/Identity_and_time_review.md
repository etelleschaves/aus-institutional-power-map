# Identity and source time review

7 October 2026 · Five proposals pending substantive review

This batch implements safe local observation fields and preserves unresolved identity boundaries. It does not add a shadow-minister template, electoral division, individual parliamentary place or continuity edge. All five proposals below remain pending; factual source observations are separate from analyst modelling choices.

## Source findings

| Finding | Official sources |
| --- | --- |
| The PEO distinguishes ministers in the executive government from opposition shadow ministers who scrutinise government and speak on assigned policy areas. Shadow Cabinet is an opposition arrangement, not Cabinet. | [b16-identity-peo-shadow](https://peo.gov.au/understand-our-parliament/parliament-and-its-people/people-in-parliament/ministers-and-shadow-ministers) |
| The AEC describes a division as an electoral geographic area and House representation as one elected member per division. The common word seat does not itself resolve a persistent office identifier. | [b16-identity-aec-glossary](https://www.aec.gov.au/footer/Glossary.htm) |
| AEC guidance says changed divisions apply to electing House members at the next federal election, while enrolment changes follow determination; an intervening by-election uses existing divisions. | [b16-identity-aec-redistribution-faq](https://www.aec.gov.au/faqs/Redistributions.htm) |
| Naming guidance permits retention or change of names in redistribution and is non-binding. The ACT announcement supplies an example where names persist despite boundary changes; its formal determination date was still future at observation. | [b16-identity-aec-naming](https://www.aec.gov.au/Electorates/Redistributions/guidelines.htm), [b16-identity-aec-act-announcement](https://www.aec.gov.au/media/2026/07-08.htm) |
| The GIS index separately records dataset status, redistribution edition and election application. A geographic dataset label is therefore not a sufficient substitute for a versioned membership-universe specification. | [b16-identity-aec-gis-index](https://www.aec.gov.au/electorates/gis/gis_datadownload.htm) |

## Pending modelling decisions

| Decision | Proposal and limits | Review needed |
| --- | --- | --- |
| b16-ip-01 — Shadow-role classification boundary | Never classify a shadow-minister description as minister, assistant_minister or political_adviser merely by matching or shortening its title. Preserve Shadow wording and opposition context. Keep ministerial office, shadow role, parliamentary membership and any portfolio responsibility separate. This is a project modelling proposal, not a claim that every party spokesperson is a government office. | Specific taxonomy and scope review before adding a new template or shadow-role description. |
| b16-ip-02 — Candidate shadow-role taxonomy extension | Consider a dedicated shadow_minister template, provisionally within parliament_membership because that family already covers recognised opposition and party roles. A separate parliamentary-political-role family is an alternative requiring explicit taxonomy migration. Shadow assistant-minister and party spokesperson categories need separate title evidence and must not be silently included. Family placement is analyst inference. It does not assign executive powers, employment status, legal office character or a one-to-one correspondence with the government ministry. | Choose family, inclusion rule and existence rule after reviewing a dated official shadow-ministry source. No template is added in this file. |
| b16-ip-03 — House membership versus geography | Future division-linked membership descriptions should reference a separately versioned electoral-division context and a chamber-specific membership basis. Retain gpo-0005 as the historical aggregate; record any later decomposition mapping without recycling its ID or adding the aggregate to individual-place counts. No individual division-linked places, boundary geometry, current capacity or holder assignments are created here. This model must not be copied directly to Senate places, multi-member constituencies or wards. | Review the chosen dated universe, source edition, division scope and membership identity rules before population. |
| b16-ip-04 — Redistribution and continuity | Treat name match, name change, spatial overlap and reused external codes as candidate links, not identity verdicts. Require a dated continuity review for rename, transfer, abolition, creation, split or merge, with before/after source versions and an explicit outcome: continue, distinct, related-successor or unresolved. An official naming recommendation does not determine ontology identity. Pending evidence leaves records distinct or unresolved rather than forced into continuity. | Evidence-backed reviewer decision for each continuity event; no automatic canonical or local-ID merge. |
| b16-ip-05 — Claim-scoped time | Use a sidecar for separate observation, page publication/update, source-edition, announcement, determination and purpose-specific effective-event fields. Each asserted date needs a locator and claim scope; unknown dates stay null. Permit event text when an exact date is not evidenced. Never copy accessed_on into role validity. A source update does not reverify every claim it contains, and a planned future event is not completed merely because it has a date. | Review temporal field semantics and dated evidence before changing any inherited valid_from or valid_to. |

## Dates retained without invented validity

The ministry list and supporting guide describe 1 July 2025. They were inspected on 7 October 2026. Neither date becomes an office commencement date. The House committee's appointment narrative concerns the committee, not the start of each chair/deputy/secretary role. A historical Senate order mentioned on a committee page is not a newly inspected legal instrument.

The AEC ACT announcement describes a planned determination on 8 October 2026. That is after this observation date, so completion and electoral-effective dates stay null. Announced retention of names with boundary change demonstrates why a name match cannot decide institutional continuity. These examples establish modelling requirements, not approval of a specific redistribution or office lifecycle.

The [time sidecar](source-temporality.json) records named date meanings, source IDs and context observations. The [research record](research-identity.json) supplies precise source locators and additional limits. All 83 new positions still have null valid_from, valid_to and capacity, with current and vacancy status not_assessed.

## Applicability and release gates

Two [applicability observations](applicability-observations.json) propose applicable for the selected executive-title categories and committee-role categories in Commonwealth scope. Both remain pending. They do not approve all roles in those domains, change any of the 480 baseline applicability verdicts, or supply a completeness denominator.

The source facts may support a later reviewed extension, but this batch does not apply any of the five pending decisions to canonical data. Holder research, canonical import and MCP deployment remain separate gates. There is no outreach.
