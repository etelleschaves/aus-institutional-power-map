# AusTender post-ingest verification

**Manifest:** `man-5f8dbf3a69ca5efea31c2eb90d54879f`  
**Manifest SHA-256:** `3e3aff7f1933353c6e7cb4bca543986256daa2641286c7a39adf0d720abf7f3f`  
**Receipt SHA-256:** `e7656a4784b82bced4132065a2c2d23ed6785cde1ffff19b56fef374e32e1a35`  
**Verification status:** `pass`  
**Canonical write performed by verification:** `no`  
**MCP deployment performed:** `no`

## Outcome

The applied ingest contains 2,377 source records: 2,361 created, 5 matched and 11 unresolved. All 2,362 distinct resolved canonical records have at least one evidence link.

## Verification checks

| Check | Result |
|---|---|
| The immutable application receipt has not changed. | `pass` |
| The receipt identifies the exact approved manifest on disk. | `pass` |
| The application receipt records that MCP deployment was not performed. | `pass` |
| Receipt write counts equal the approved manifest write plan. | `pass` |
| Live canonical table counts equal the committed receipt counts. | `pass` |
| Every approved entities action is present. | `pass` |
| Every approved events action is present. | `pass` |
| Every approved relationships action is present. | `pass` |
| Every approved evidence sources action is present. | `pass` |
| Every approved source records action is present. | `pass` |
| Every approved identity resolutions action is present. | `pass` |
| Every approved review queue action is present. | `pass` |
| Every approved evidence anchor is present. | `pass` |
| Every approved record-to-evidence link is present. | `pass` |
| The completed ingest run preserves the approved adapter and audit counts. | `pass` |
| Every source record has the approved key, type, resolution and canonical target. | `pass` |
| Resolution-status totals equal the approved ingest accounting. | `pass` |
| Record-type totals equal the approved ingest accounting. | `pass` |
| Every distinct created or matched canonical record has evidence. | `pass` |
| The eleven held source records remain unmatched with no canonical target. | `pass` |
| Every held record has its approved open review item and no extra run item exists. | `pass` |
| All five contracts blocked by the held identity remain absent canonically. | `pass` |
| The held National Environmental Protection Agency identity was not created. | `pass` |
| The four interval-identical relationship consolidations retain both basis events. | `pass` |
| The ingest run points to the single archived AusTender source snapshot. | `pass` |

## Deliberately unresolved

`National Environmental Protection Agency` remains uncreated. Its five contract notices remain outside the canonical event and relationship tables, represented by 11 unmatched source records and 11 open review items.

Excluded contract notices: `CN4167571`, `CN4219629`, `CN4227710`, `CN4245807`, `CN4248599`.

## Boundary

This report is a read-only verification of the local canonical PostgreSQL state. It does not register, start or deploy an MCP service.
