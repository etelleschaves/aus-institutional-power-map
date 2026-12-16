# Diplomacy and consular offices: P's pilot review

11 October 2026

P recommends **seven source-description admissions across four contexts**, pending your approval. Here P is the assistant performing the review role, not a claim that a human reviewer has approved the findings. The current catalogue remains **665 descriptions and 273 contexts**. Nothing in this package has been applied.

This is a head-and-deputy pilot for an embassy, a high commission, a multilateral mission and a consulate-general. It tests the diplomatic family while keeping Australian governmental jurisdiction, host geography, representational destination and accreditation separate. It is not a census of these missions or Australia's overseas workforce.

## Decisions for approval

Each recommendation admits one published description, not a person, a legal-office finding or an enduring identity. Approving a row also permits its source-scoped context to be added once, shared by any other approved rows in that context.

| Decision | Published description | Context | P's recommendation and justification |
| --- | --- | --- | --- |
| DP1 | Ambassador to Japan | Australian Embassy, Tokyo | Admit using `ambassador`. The first leadership profile explicitly supplies this title. [Mission evidence](https://japan.embassy.gov.au/tkyo/ourpeople.html). |
| DP2 | Deputy Ambassador | Same Tokyo context | Admit using `diplomatic_mission_deputy`. The separate deputy title field distinguishes it from DP1. Retain the adjacent charge-role caveat below; do not create another office from it. [Mission evidence](https://japan.embassy.gov.au/tkyo/ourpeople.html). |
| DP3 | High Commissioner | Australian High Commission, Wellington | Admit using `high_commissioner`. The official directory lists this role under its selected Wellington office. [Directory evidence](https://www.directory.gov.au/portfolios/foreign-affairs-and-trade/department-foreign-affairs-and-trade/dfat-overseas-representation/n/new-zealand/wellington). |
| DP4 | Deputy High Commissioner | Same Wellington context | Admit using `diplomatic_mission_deputy`. The directory separately lists the deputy; it is not a second high commissioner or an automatically equivalent title. [Directory evidence](https://www.directory.gov.au/portfolios/foreign-affairs-and-trade/department-foreign-affairs-and-trade/dfat-overseas-representation/n/new-zealand/wellington). |
| DP5 | Permanent Representative and Ambassador to the United Nations | Australian UN mission, New York | Admit one compound description using `permanent_representative`. Do not split Ambassador into another office. [Mission evidence](https://unny.mission.gov.au/unny/aboutus.html). |
| DP6 | Deputy Permanent Representative and Ambassador to the United Nations | Same UN mission context | Admit one compound description using `diplomatic_mission_deputy`. The source gives it a separate deputy section; retain both title components. [Mission evidence](https://unny.mission.gov.au/unny/aboutus.html). |
| DP7 | Consul-General Los Angeles | Australian Consulate-General, Los Angeles | Admit using `consul_general`. This is the opening role phrase with the personal prefix removed. Punctuation in the page title and expanded wording elsewhere do not create extra offices. [Mission evidence](https://usa.embassy.gov.au/people/consul-general-los-angeles). |

The [structured recommendations](recommendations.json) contain exact mappings, reasons, evidence locators, context dependencies and safeguards. No new template is needed. If all seven are approved and later applied, the catalogue would contain **672 descriptions and 277 contexts**; five existing templates would become used, taking mechanical template use from 99 to 104 of 217. These are conditional counts, not the present catalogue.

## Qualifications that travel with approval

**Tokyo:** the deputy profile also reports a charge-role appointment in January 2026 and a deputy commencement in July 2025. These are source-reported events associated with an unnamed profile, not source publication dates or the offices' validity dates. The page does not settle whether the descriptions were simultaneously occupied or whether an acting arrangement continued. DP2 preserves the explicit deputy title without deciding that question. [Tokyo source](https://japan.embassy.gov.au/tkyo/ourpeople.html).

**Wellington:** the directory is marked updated **5 March 2026**. That does not establish October staffing or role validity. A separate mission page describes Wellington and Auckland collectively representing Australia in New Zealand, Tokelau and Pitcairn Islands. This collective statement and the directory's administrative country-responsibility field are not allocated as individual accreditation. The mission page's **20 March 2025** commencement statement is also not an office-creation date. [Directory](https://www.directory.gov.au/portfolios/foreign-affairs-and-trade/department-foreign-affairs-and-trade/dfat-overseas-representation/n/new-zealand/wellington), [mission overview](https://newzealand.embassy.gov.au/wltn/aboutus.html).

**UN mission:** New York is its host city; the United Nations is its representational destination. The structured host-country value, United States, is explicitly an analyst's geographical normalization from New York, NY—not a quoted country field or a diplomatic accreditation finding. The DFAT address block ends with the organisation's name, which must not be parsed as a country. The UN mission is not the New York consulate. [DFAT entry](https://www.dfat.gov.au/about-us/our-locations/missions/australian-mission-to-the-united-nations-in-new-york), [mission location](https://unny.mission.gov.au/unny/australia.html).

**Los Angeles:** the published consular/passport service area is retained separately, including its partial-state qualifiers. It is not treated as a formal consular district or evidence of nationwide representation. No deputy, honorary status or separate trade office is inferred. [Service-area evidence](https://usa.embassy.gov.au/our-locations), [DFAT location](https://www.dfat.gov.au/about-us/our-locations/missions/Pages/australian-consulate-general-in-los-angeles-united-states-of-america).

All seven proposals retain provisional identity, unassessed currentness and vacancy, and null holders, validity dates, capacity and canonical identity. Their `office` form is an analytical description, not statutory or employment certification. Detailed duties were not researched, so function facets remain unknown. Mission-wide remit and multi-agency presence do not establish each role's powers or employer. Alternate labels on control pages are not approved aliases.

## Evidence coverage and verification

The [source register](sources.json) records **16 HTML observations: four primary title pages and twelve context, wording or date controls**. The [source-universe reconciliation](source-universes.json) defines four one-page selections and accounts for all **seven selected title occurrences**, each as a proposed addition. It excludes other title-bearing fields by design; there is no whole-page, whole-mission or national completeness claim. Other Tokyo leadership profiles are known future research, not missing-office findings.

The HTML was read through the web tool on 11 October 2026. Remote bytes were not archived. Local hashes bind the curated research files, not a reproducible remote HTML edition. Search crawl estimates, URL digits and unrelated footer dates are not publication or office-validity evidence. Holder names, contact values and career histories are not retained; the few anonymous temporal caveats serve only to prevent unsupported date claims.

The [scope](scope.json) records the authorization and boundaries. The [preservation baseline](preservation-baseline.json) covers **453 prior package files, 30 receipts and five canonical files**, with 423 prior receipt artifact references checked against their recorded hashes. Only the mutable government-positions navigation may change outside this new review package. The [verification receipt](verification.json) records the gate, tests and independent assistant review; [validator](validate_research.py) and [tests](test_research.py) make the checks rerunnable.

All **88 tests passed**, along with the research gate and the existing batch-21 catalogue gate. Preservation checks use the fixed historical package scope, allowing future sibling batches without weakening protection of earlier files. Independent source and prose review found no blocking issues. These checks validate the recorded research and its safeguards, not national completeness or live occupancy.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/diplomacy-review.2026-10-11/validate_research.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/diplomacy-review.2026-10-11 -p 'test_*.py'
```

## What remains

The [gap register](gaps.json) keeps charge-role interpretation, formal accreditation, wider mission staffing, cross-agency roles, other countries, office-specific mechanisms and source/identity work open. Consul, honorary consul, diplomatic officer and special envoy would still lack standalone examples after these admissions. Joint/intergovernmental/inquiry arrangements and military justice are the next proposed families, not researched additions in this package.

All prior holds remain: C3, R10–R11 and gpo-0648/0650/0651/0652. No individual identity question is decided. There are no catalogue or canonical changes, database writes, authority/appointment/accreditation graph edges, holder collection, outreach or MCP deployment.

**Next gate:** approve, deny or amend DP1–DP7. Only then should a separate population batch apply the approved descriptions and their dependent contexts.
