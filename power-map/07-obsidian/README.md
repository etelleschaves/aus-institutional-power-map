# Obsidian research views

This directory separates disposable canonical projections from protected researcher commentary.

- `generated/` is produced from a content-addressed canonical snapshot. Every filename is an immutable canonical record ID. Do not edit these notes; regeneration replaces them.
- `research-notes/` is never overwritten or deleted by the exporter. Create a companion note named `<record-id> research.md` when commentary is needed.

Generated notes are navigation and evidence-inspection views, not a second database. The PostgreSQL store remains canonical. Commentary does not change a canonical record until it passes the normal proposal and review workflow.

Regenerate the current view from the vault root with:

```bash
power-map/system/.venv/bin/power-map obsidian-export \
  --snapshot power-map/06-phase3/local-refresh.2026-10-01/canonical-snapshot.json \
  --output power-map/07-obsidian
```

Start browsing at `generated/index.md`. The application section links to the APRA 2021 outcome and current-snapshot continuity views when the source snapshot contains that corpus, and to `generated/applications/commonwealth-procurement-landscape.md` when the snapshot contains the verified SON3751667 procurement population.

## Current local snapshot

The 1 October 2026 refresh contains **3,193 generated Markdown notes**, including the 33 people, five bodies, 36 appointment events and 36 memberships from the confirmed appointments batch. [Refresh details and local read models](../06-phase3/local-refresh.2026-10-01/README.md).

Start the appointments cohort at its five bodies:

For person, body, role and date filtering, open the [local appointments browser](../apps/appointments-browser/index.html) in a web browser. It uses this same frozen snapshot, keeps all six holds separate and links back to these stable-ID notes. [Usage and verification](../apps/appointments-browser/README.md).

Its **Shared appointees** tab adds the approved local person-by-body comparison, declared-term timelines and record-specific evidence. These are computed, non-canonical intersections, not additional generated relationships or proof of actual concurrent service. [3 October acceptance checkpoint](../09-appointments-interlocks/STATUS.overlap.2026-10-03.md).

- [ACCC Commission](generated/entities/ent-a18cc45239c55f06863bd18f441af86c.md)
- [APRA Executive Board](generated/entities/ent-c8c185f2313b5cc5b6af6c3d5c7d3be1.md)
- [Board of Taxation](generated/entities/ent-bbde1b0f027859059ccfb0067ad89da0.md)
- [RBA Monetary Policy Board](generated/entities/ent-632ecda81da25a949c1833ef0722497f.md)
- [RBA Payments System Board](generated/entities/ent-59bcf1f3a5ff59d3a3bcfa514f95907d.md)

Follow each body's linked events and memberships to inspect role qualifiers, exact evidence anchors, original/reviewed dates and the register-declaration caveat. Six held appointments are excluded from canonical person/event/membership notes; their evidence can still appear in source notes. See the [P review](../09-appointments-interlocks/review/outputs/p-review.2026-10-01/P_agent_assisted_review.md) for the holds and release conditions. This is a bounded cohort, not a complete board census; shared people do not establish coordination or influence.

PDF links prefer an explicitly identified PDF page. Where a locator specifies only a printed page, the document opens without a guessed viewer page; the exact printed locator remains visible. Research notes are unchanged. MCP, HTTP and site deployment remain paused.
