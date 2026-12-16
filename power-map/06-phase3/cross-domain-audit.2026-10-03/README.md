# Roadmap reconciliation and cross-domain audit

**Date:** 3 October 2026  
**Status:** Requested steps 1–2 complete; prototype remains proposed

The working [master plan](../../../Australian_institutional_power_map_implementation_plan.md) and [Phase 3 index](../../Phase_3_index.md) now distinguish delivered work from historical milestones and remaining gates. The new [project checkpoint](../../Project_checkpoint.2026-10-03.md) consolidates the recorded state. Earlier dated/locked reviews and source snapshots are preserved.

The [cross-domain audit](Cross_domain_link_audit.md) found no exact-ID overlap or direct canonical connection between the three primary application populations. APRA provides one exact-ID bridge between procurement and **historical reform context**, not the 2026 position-claimant population. Two body-parent references are contextual review metadata only; three Treasury-labelled IDs need separate identity review before aggregation.

## Artifacts

- [Machine-readable audit](cross-domain-audit.json): all 372 primary entity IDs, comparison results, APRA's backing records, five body-context assessments, identity-gap records and source/anchor catalogue.
- [Proposed prototype scope](Institutional_profile_prototype_scope.proposed.md): APRA first, with optional ACCC comparison; not implemented or approved by this audit.
- `audit_links.py`: deterministic read-only computation against pinned files; no database or network operations.
- `test_audit_links.py`: ten focused tests, including synthetic exact-ID/name separation, evidence failure, context separation, unchanged holds and unresolved Treasury identities.
- [Verification](verification.json), [test output](audit-tests.txt) and [checkpoint lock](audit-checkpoint-lock.json).
- `before/` and `after/`: preserved roadmap copies. Protected-artifact hashes demonstrate unchanged source data, apps, prior releases, generated notes and researcher notes.

## Reproduce

From the vault root:

```sh
power-map/system/.venv/bin/python power-map/06-phase3/cross-domain-audit.2026-10-03/audit_links.py --check
power-map/system/.venv/bin/python -m unittest discover -s power-map/06-phase3/cross-domain-audit.2026-10-03 -p test_audit_links.py -v
power-map/system/.venv/bin/python power-map/06-phase3/cross-domain-audit.2026-10-03/checkpoint.py --check
```

The final command also checks that protected working artifacts still match this checkpoint. A later authorized application change can intentionally differ from those working hashes; it must use a successor record, not rewrite this historical packet. The prior 216-Python/13-JavaScript application acceptance is preserved; those full suites were not rerun for this documentation and read-only audit task.

No canonical database connection, identity decision, canonical queue mutation, hold release, new application or deployment occurred. No external source availability or current website state was checked. The frozen-site publication is reported from its existing release record, not asserted from a new live inspection. MCP and HTTP activation remain paused.
