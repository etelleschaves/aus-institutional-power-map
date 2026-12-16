# Article Lens local reader

Buildless, read-only companion to the versioned Lens 0.2 research packets.
Open `index.html` on this computer after generating `data.js` with the Lens 0.2
build tool. There is no server dependency, backend, URL-ingestion endpoint,
database mutation, canonical import, analytics or automatic website request.
External source citations open only on a deliberate click.

The existing Institutional Atlas and original reviewed packets are unchanged.
The reader displays the validated bundle generated from the same claim,
evidence, qualifier and coverage records used by the local checks.

## Institutional Reading

The first/default view is now **Institutional Reading**, followed by the eight
existing evidence and audit views. Choosing another case opens its reading.

For *Out of gas*, it includes the complete central finding, section 1 (including
the modelling boundary), and section 2 with all seven institutional workstreams
from the preserved local study. Paragraphs, emphasis, qualifications and all 39
citation occurrences are retained. Section links help navigate the long reading;
related-claim buttons open the existing evidence dialogs. These buttons are
navigation aids, not sentence-level verification of the essay.

BBC and Regis now have separately authored seven-section institutional studies,
replacing their initial claim-list readings. BBC explains the disclosure chain,
operational response, ministers, announced review and contested exposure. Regis
explains the development announcement, corporate actors, tenure, regulatory
boundaries and community relationships. Both distinguish documented roles from
unverified powers/actions, retain later-evidence and access limits, and link back
to the unchanged claims. Full-source links and integrity details identify each
study; their new editorial review is separate from the original packet review.

The build tool projects the narrative into `data.js` without changing any reviewed
packet or study. It checks the Grattan study's exact hash, section boundaries,
all seven workstreams, citation safety and related-claim references before writing.
The authored-study manifest separately pins both new essays and requires every
main section in order; a changed hash or omitted section stops the build.
Narrative text is rendered as text nodes and safe links, never executable HTML.
Claim filters do not hide narrative passages; later evidence remains labelled.

The [new-study review](../../14-article-lens/v0.2/review/bbc-regis-narrative-review.2026-10-20.json)
records substantive checks and access limits; the
[verification receipt](../../14-article-lens/v0.2/review/bbc-regis-narrative-verification.2026-10-20.json)
records technical checks. Earlier receipts describe earlier artifacts, not these
new studies. Neither assistant review nor passing tests is human approval.

## Reading boundaries

- Claim mode is distinct from evidential status. Proposals, announcements and
  conditional authority are not shown as completed acts.
- Every claim opens a keyboard-accessible dialog with exact claim text,
  attribution, conditions, qualifiers, original limits, typed dates and evidence.
- The strict publication filter excludes claims using later or unknown-dated
  substantive sources. It also excludes explicitly later content versions.
  Publication before the cutoff does **not** establish historical page contents.
- Actor discovery remains separate from inventory matching and participation.
- Recommendations, quantities, open questions and provenance remain complete
  rather than silently disappearing under claim filters.
- The page displays the Lens 0.2 review, never borrowing the original review
  as approval of new annotations. Neither review is human P approval.
- Calculation discrepancies are exposed, not substituted into source claims.

## Checks

```sh
node --check power-map/apps/article-lens/reader.js
node --test power-map/apps/article-lens/reader.test.cjs
```

`reader.test.cjs` exercises filtering, link safety and the generated real bundle,
including a DOM-stand-in smoke test of every view and claim dialogs in all three
cases, plus exact rendered reading paragraphs and all seven workstreams.
Browser interaction, CSP, focus behaviour and responsive layout are
separate checks; these tests do not claim to verify them.
