# Article Lens packet v0.1.0

Read this when saving a repeatable Article Lens run in MAW-AUS. The authoritative
machine contract is `power-map/14-article-lens/schema.json` in the project root.
This is a noncanonical research format, not an import format or legal opinion.

## Location and invocation

Find the MAW-AUS root from the user's selected workspace, or the resolved skill
path (this skill lives under `power-map/14-article-lens/skills/`). Do not assume
the current directory is the root. The project's existing Python is
`power-map/system/.venv/bin/python`. From the root:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "Services Australia"
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py validate
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py render --check
```

The lookup is a bounded name/alias search, not an identity adjudicator. Inspect
candidate records and their type, jurisdiction, date and organisational layer.
Inventory manifests pin the exact files searched; stale data must be disclosed,
not silently replaced. New snapshots need a new manifest and rechecked matches.

## Packet fields

All objects reject unknown fields; use the schema for exact required fields.
IDs are local to the packet. Never join across packets by an ID or label alone.

- `schema_version`: `0.1.0`; `packet_id`: stable lowercase identifier; `title`.
- `created_on`: ISO day; `inventory_manifest`: root-relative path to the pinned
  inventory manifest; `inventory_sha256`: SHA-256 of those exact bytes.
- `article`: `source_id`, `cutoff` (ISO day) and `cutoff_basis`. Cutoff is the
  analysis boundary, not a claim that every fact was public then. Disclose any
  assumption in the basis.
- `scope`: `summary`, `jurisdictions` (strings), `research_as_of` (ISO day),
  `limitations` (strings). Scope describes the selected event, not every topic
  or background name in the article.
- `sources`: each has `id`, `title`, `url`, `kind` (`news`, `official`,
  `company`, `research`, `other`), `publication_date`, `retrieved_on`, `access`
  (`full_text`, `partial`, `search_only`, `blocked`), `inspection_note`, and
  `availability_at_cutoff` (`before_or_on`, `after`, `unknown`). URLs must be
  non-credentialed HTTPS. Record actual inspection; no source body is implicitly
  archived by this packet. A live link does not freeze its contents.
- `evidence`: each anchor has `id`, `source_id`, `locator`, `paraphrase`,
  `role` (`support`, `counter`, `context`, `metadata`). Prefer short original
  paraphrases; copying articles is not required. A blocked source cannot support
  a substantive finding. Search-only evidence supports only the inspected
  snippet/index scope, which must remain visible.
- `entities`: each has `id`, `label`, `kind` (`organisation`, `body`, `office`,
  `person`, `arrangement`, `programme`, `product`, `asset`, `reform`, `system`,
  `project`, `place`, `event`, `collective`, `unresolved`), `discovery` (`explicit`, `resolved_reference`,
  `external_documented`, `jurisdictional_lead`, `context_only`), `rationale`,
  `evidence_refs`, and `inventory`. Discovery explains how it entered this case,
  not certainty of legal responsibility.
- Entity `inventory`: `status` (`canonical_match`, `research_only`,
  `no_match`, `ambiguous`, `not_checked`), `queries` (strings), `matches`
  (objects with `inventory_id`, `pointer`, `record_id`, `label`), `note`.
  Matches point to the pinned inventory's actual JSON records (RFC 6901).
  Canonical matches must reference entity rows, not aliases alone. No-match
  means no candidate returned for those queries within the manifest's canonical
  name/alias universe; it never means absent everywhere. A research-only match
  is not a canonical identity assignment. An ambiguous candidate is not a match.
  All nine current canonical entity types are representable: `scheme` is called
  `programme` in the local report; the other canonical names are retained. A
  project or technical system must not be squeezed into an unrelated canonical
  type merely to obtain a match. Unresolved classification remains a research gap.
  In the research spine, jurisdiction rows map to `place`, individual position
  descriptions to `office`, and position pools to `collective`. A person cannot
  inherit an office's identity by matching its title. These are descriptive
  research references, not adjudications that every listed job is a legal office.
- `claims`: each has `id`, `text`, `kind` (`reported_action`,
  `documented_action`, `authority`, `announcement`, `jurisdiction`, `identity`,
  `analysis`, `negative_finding`, `unknown`), `status` (`source_reported`,
  `supported`, `unresolved`), `entity_ids`, `evidence_refs`, `attribution`
  (string or null), `event_date`, and `limits` (strings). Distinguish a source's
  account from independently established action. `unknown` is always unresolved.
  An authority claim needs an actual basis and scope; a press statement about a
  role does not automatically establish statutory powers. `negative_finding`
  means evidence for absence, not absence of evidence.
- Dates use `{ "value": "2024-05", "precision": "month" }`, with `day`, `month`,
  `year`, or `unknown` precision. Unknown has null value. Do not convert partial
  dates to invented first days or use publication date as action date.
- `connections`: each has `id`, `from`, `to` (entity IDs), `predicate` (plain
  case-specific text), `kind` (`action`, `authority`, `context`, `hypothesis`),
  `claim_ids`. Every edge is supported or qualified by those claims. It is not a
  canonical predicate. Jurisdictional leads cannot receive action/authority
  edges until evidence changes their discovery disposition. Unresolved claims
  can only produce hypothesis edges. A context edge is never an action.
- `report`: ordered sections, each with `heading`, `claim_ids`. The renderer
  uses the claims themselves, so it cannot silently add unsupported prose.
- `gaps`: each has `id`, `question`, `entity_ids`, `evidence_refs`, `reason`,
  `next_evidence`. An empty evidence list is permitted for a question, not for a
  substantive supported claim.
- `review`: `status` (`draft`, `assistant_reviewed`), `reviewer` (string or null),
  `reviewed_on` (ISO day or null), `note`, `human_approved` (false). A separate
  assistant review is not human P approval. The packet records who actually did
  what, without borrowing approvals from prior project work.
- `controls`: all four flags are false: `canonical_record`, `canonical_writes`,
  `published`, `mcp_activated`.

## Outputs and limits

Save new packets under `power-map/14-article-lens/packets/` with distinct IDs.
Do not overwrite a reviewed packet to refresh it; create a successor run.
Run validation before rendering. `render --check` is read-only; `render --write`
generates only the named local reports from valid packets. Check commands do not
fetch websites, access a database or alter sources. Scripts check structural
invariants, identity references and dates, not legal truth or research completeness.

Each report exposes the primary article, inventory boundary, original source
inspection limits, claim attribution, late evidence, entity discovery reasons,
unresolved questions and review status. The Atlas does not yet ingest this format.
No source, actor, relationship or finding becomes canonical through rendering.
