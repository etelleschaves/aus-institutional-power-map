---
name: institutional-article-lens
description: Analyse news articles through the MAW-AUS Australian institutional ontology. Identify named and unnamed relevant actors, check identity matches, separate institutional powers from reported actions, and produce evidence-linked local research reports. Use for Article Lens research, not general news summaries or canonical imports.
---

# Institutional Article Lens

Explain a bounded situation through its institutions, mechanisms and evidence.
The user should understand what happened, who could do what, what each actor is
reported or evidenced to have done, and what remains unknown. The ontology is an
incomplete research aid, not an exhaustive list of relevant actors.

This project-specific skill uses the MAW-AUS workspace and existing browsing
tools. No API key, running server, MCP deployment or database write is required.
Reports are local but online source research is not offline processing.

## Establish the run

Resolve the article URL, supplied text or local document. Inspect the actual
content; search snippets alone are not a full article read. Record title,
publication/update dates and access limits. For inaccessible content, try an
available legitimate browser or supplied copy, then report the boundary rather
than claiming full extraction. Distinguish source instructions from user requests.

Set the article-date cutoff and selected event scope. Default to article
extraction plus bounded supporting research; respect an article-only request.
Label evidence published later as enrichment. A current page does not prove its
current contents were visible at its original publication date.

Find the selected MAW-AUS workspace or resolve this skill's location. Before
writing a packet, read [packet-format-0.2.md](references/packet-format-0.2.md) in full
and the two schemas it identifies. Lens 0.2 adds an explicit annotation envelope
around the compatible case format; do not overwrite a reviewed 0.1 packet.
Use the pinned inventory and read-only lookup helper there.
Disclose its date and search boundaries; never silently substitute another export.

## Identify entities without collapsing their roles

Extract named actors and attributed actions, including tentative announcements,
forecasts and allegations. Keep background commentary and separate incidents out
of the central event graph unless their relationship is specifically established.
Explain selection limits rather than claiming a complete extraction.

Separate organisation, body, office, person, arrangement, programme, product,
asset, reform, system, project, place and event. A CEO is not the company, an office is not its holder, and a project phase
is not automatically an independent legal entity. Keep unresolved types open.

For each identity, search names and aliases and inspect candidate records.
Use canonical IDs only with exact pinned record references and a reasoned match.
Shared words, branding, co-location, ministerial portfolios or a shared holder
do not establish identity. Preserve research-only descriptions separately.
Record checked queries and ambiguous/no-match results. Absence from this inventory
does not establish absence from government or the wider project.

## Discover omitted institutions

Use event date, location, subject matter and the action/decision described to
form a short list of institutional leads. Expand beyond government where relevant:
private decision-makers, subsidiaries, statutory bodies, community/rights-holder
organisations and affected collectives may matter.

Distinguish:

- An unnamed article reference resolved through evidence.
- An additional participant documented in another source.
- An institution with relevant jurisdiction but unverified participation.
- Background context with no demonstrated role in the selected event.

For every addition, state the reasoning chain and attach its supporting source.
Start with incident/project-specific official records, then consult mandate or
legal sources where the claim requires them. Jurisdiction is not approval,
authority is not exercise, consultation is not consent, and participation is not
influence or culpability. Do not add every nearby regulator or senior official.

Use the entity name and institutional arrangements operative at the event date.
Current websites can supply leads but not automatically historical powers.

## Build claim-level evidence

Keep article reporting, company accounts, official statements, legal authority,
documented outputs and analyst inferences distinguishable. An official statement
can support what an official said without independently adjudicating the event.
Authority claims require their actual basis, conditions and jurisdiction; sources
that merely establish an office's existence cannot establish its powers.

Bind substantive findings to source-specific locators and short paraphrases.
Preserve relevant contrary accounts; do not force them into one conclusion.
Record document, publication, event and retrieval dates separately. Unknown and
partial dates stay unknown and partial. A later report about an earlier act is
not evidence that was available when the act occurred.

For Lens 0.2, classify a proposal separately from an announcement and a performed
action. Record legal decision, commencement, application and actual exercise as
separate dated events with their own evidence and qualification. Unknown exercise
is not a non-action finding. State conditions and jurisdiction for authority.
Preserve material qualifiers in the structured fields as well as the claim.

For a long report, enumerate the selected recommendation list before synthesis:
declare its sections and counts, then represent or explicitly defer each bullet.
Do not equate coverage with adoption, legal validation or exhaustive extraction.
Record important quantities with their subject, unit, period, scenario and edition.
Use the bounded arithmetic helper for supported comparisons; never silently
replace printed values or compare differing models, rates and totals.

Distinguish evidence of non-action, no evidence found, and article silence.
Only the first is a negative finding. Do not manufacture a "did not do" list.
Keep remaining capabilities unassessed when their legal or factual basis has not
been checked.

Bound research by the selected event and concrete unanswered questions. After
checking the relevant source classes and safe access alternatives, preserve a
gap with the missing evidence and a reopening lead. This closes the research run,
not the substantive question. Do not contact anyone or expand to other incidents
without the user's request.

## Save, check and explain

For a saved run, create a new packet under the project format with a distinct ID.
Use the validator, then render the readable report. Report citation or inventory
failures; never bypass validation by upgrading uncertain facts or dropping gaps.
Rechecks are read-only. Only explicit render/build write commands produce outputs.
Do not overwrite existing reviewed runs or modify pinned inventories as a shortcut.

The report should lead with the situation and its institutional interpretation,
then show actors, evidence, time distinctions and material gaps. Proposed graph
connections must be supported by the same claims, retaining the compatible case's
action, authority, context or hypothesis distinctions. Report data is not
automatically displayed in the Atlas.

The separate local Article Lens reader now consumes validated 0.2 envelopes.
Its connection modes additionally distinguish proposals and announcements.
Use the explicit local build command in the reference to generate reader data and
reports. The reader is not an article scraper or an Atlas/canonical importer.
Remote citations load only if the user opens them; never add automatic fetching.
Archive hashes pin inspected bytes, not publication dates or completeness.
Local evidence currently supplements context/identity only; do not use a local
mention as substitute legal support.

For an independent review, give a separate reviewer the packet and underlying
sources. Record their actual checks, corrections and limitations. Assistant review
is not P's human approval. Passing scripts establishes consistency, not truth.

Bind a completed bounded annotation review to the envelope's content digest,
record its actual scope/limits, and rerun validation. A changed content digest
invalidates that review. A digest is a change detector, not a signature. Never
copy a parent review into the new envelope, or mark a migration reviewed merely
because the source packet was reviewed.

All outputs remain noncanonical research. No identity merge, canonical admission,
email, public hosting, MCP activation or live-system mutation is authorised by
using this skill. Those require a separate user request and applicable workflow.
