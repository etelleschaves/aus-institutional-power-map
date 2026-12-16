# Institutional Article Lens

20 October 2026 · Current release: **Lens 0.2**

Open the [local Article Lens reader](../apps/article-lens/index.html).
It presents the preserved Grattan, BBC and Regis research through searchable claims,
actors and typed connections, time distinctions, recommendations, quantities,
questions and evidence. Nothing is published or imported into the ontology.

The [0.2 release guide](v0.2/README.md) describes the new contracts, checks,
versioned packets, review boundary and remaining work. The reusable skill now
defaults to that workflow. Original reviewed packets, reports and source receipts
remain unchanged; the [preservation manifest](v0.2/preservation.json) pins them.

## Historical 0.1 release record

The following records the earlier 0.1 release and its limits. Its references to
future reader work are superseded by Lens 0.2, not claims that those old packets
were retrospectively changed or newly approved.

20 October 2026 · Version 0.1 record

The Article Lens turns an article and bounded supporting research into a local,
evidence-linked explanation of institutions, actions and unresolved questions.
This release contains a reusable skill, a structured research format, a
read-only validator and lookup helper, and two assisted pilot packets. It is not
an automated article scraper, a legal opinion or a canonical ingestion service.

## Use the skill

Ask Codex:

> Use $institutional-article-lens to analyse this article against MAW-AUS,
> investigate relevant unnamed actors, and save a sourced local report.

The maintained skill is at
[skills/institutional-article-lens/SKILL.md](skills/institutional-article-lens/SKILL.md).
It is linked from the local Codex skills directory as `institutional-article-lens`;
the maintained files stay in this project. No settings or MCP configuration files
were changed.
Its [packet reference](skills/institutional-article-lens/references/packet-format.md)
describes the on-disk contract. The skill guides an agent using available tools;
it does not itself run a service or make the static Atlas accept URLs.

An analysis request does not authorise source contact, email, publication,
identity merging, canonical admission or MCP activation. Online research still
uses the configured browsing tools; local report storage is not a promise of
offline model processing.

## Read the pilot reports

- [BBC portal incident and response](reports/bbc-openai-2026-09-24.md)
- [Regis underground developments](reports/regis-underground-2024-05-07.md)

The packets are selected research cases, not full lists of every name in their
articles. They exercise different failure modes: unnamed government responders
in the first; corporate approval, environmental records, tenure and local
jurisdiction in the second. Their evidence remains attributed and bounded.
They are regression examples, not unquestionable ground truth.

The readable reports are generated from the same claims, source anchors and
entity records used for validation. They expose discovery reasons, inspection
limits, inventory references, later evidence and unresolved questions. Source
bodies are not archived by this release; remote pages may change.

## Verified checkpoint

The 20 October release passes 39 automated tests, validation and deterministic
report checks for both pilot packets, skill-format validation, and all nine
listed preservation hashes. The skill link was verified on disk; discovery in
the app's skill picker was not tested.

Both pilots received separate bounded assistant source review. The BBC review's
two findings were corrected; its reviewer could not independently access the BBC
body. The Regis review retained index-only DWER evidence and unresolved instrument
scope. Neither review is human P approval or a complete factual/legal audit.
Exact hashes, checks and post-review changes are recorded in
[release verification](review/release-verification.json).

A separate assistant also tested the workflow on a Sydney Metro opening release.
It found a project-specific regulator account for an institution omitted from the
article and kept approval, launch announcement and unresolved decision authority
separate. The preserved test packet remains a draft outside the pilot directory.
See the [forward-test receipt](review/forward-test.json) for the test's limits.

The next reader-layer work should make these audit-heavy packets easier to
explore, with concise explanations and expandable evidence. Structured date
bounds and versioned updates within mutable pages are recorded design follow-ups,
not features already implemented.

## Reproduce the checks

Run from the MAW-AUS root:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "Services Australia"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py validate
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py render --check
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/14-article-lens/tests -p 'test_*.py' -v
shasum -a 256 -c power-map/14-article-lens/preservation.sha256
```

Only `render --write` generates the named report files. Validation, lookup and
render checking do not access websites, databases or the MCP. The validator
checks structure, references, dates, pinned inventory bytes and selected semantic
invariants. It cannot establish the truth of a paraphrase or prove that a search
found every relevant actor.

## Identity and evidence boundaries

The [inventory manifest](inventory.json) pins the 1 October canonical snapshot
(535 entities, 834 aliases) and the 12 October government-spine catalogue
(279 bodies, 675 position descriptions, 41 jurisdiction/scope records).
These are different record populations. A spine description is not a canonical
identity or proof of a current officeholder.

The lookup returns candidate names and aliases. Matches still need inspection of
type, jurisdiction, organisational layer and time. A `no_match` result is bounded
to the recorded queries and pinned canonical inventory. It says nothing about
absence from the broader project or the world.

An entity's discovery status is separate from its inventory match. Being named
in an article, being documented in another source and being jurisdictionally
relevant are different routes into a case. None alone establishes liability,
influence or an exercised power.

Each claim preserves its attribution and limits. Graph connections remain
case-local descriptions typed as action, authority, context or hypothesis.
Evidence of non-action is distinct from no evidence found or article silence.
Later publication never becomes article-date knowledge merely because it
describes an earlier event.

## What remains separate

This release does not change the Atlas or Decision Case Workbench. A future local
reader can consume validated packets through a dedicated adapter. The old
decision-case format has not been stretched to classify every article as a
reform or institutional decision.

The original ontology, selected canonical and spine inputs, source seed,
Atlas implementation and historical case are protected by the nine-file
[preservation list](preservation.sha256). This list is a scoped byte-preservation
check, not a backup or full-vault audit. No live database mutation is performed.

Assistant review and technical checks are recorded separately from human
approval. Creating these packets does not borrow approval from previous research
decisions or settle their substantive evidence gaps.
