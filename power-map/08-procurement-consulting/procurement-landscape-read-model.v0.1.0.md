# Procurement Landscape read model v0.1.0

**Dataset:** `commonwealth-mas-panel-contract-notices-fy2025-26`  
**Standing offer:** `SON3751667`  
**Source snapshot:** `snap-94f3aa7a57d42b4c8780a3ac04569c25`  
**Contract schema:** `../06-phase3/contracts/procurement-landscape.v0.1.0.schema.json`

## Purpose

This contract turns the verified procurement records into a transport-neutral application payload. It supports analysis and visualisation without giving an application direct database access. It does not deploy or register MCP.

The complete payload contains contract-notice drilldowns, canonical agency–supplier edges, agency and supplier profiles, category summaries, filter values, concentration measures, evidence references, review state and unresolved-record accounting.

## Population

The population is the complete AusTender report returned for standing offer `SON3751667` using Publish Date from 1 July 2025 to 30 June 2026. Contract start and end dates may fall outside that interval because they are not the population-selection field.

The raw report contains 1,028 notices. The canonical application contains 1,023 contract events and excludes five notices whose National Environmental Protection Agency endpoint remains unresolved. The 1,023 resolved relationship proposals produce 1,019 canonical relationships because four pairs of interval-identical notices consolidate while retaining both Contract Notice IDs and both basis events.

## Metric definitions

- `noticeCount` counts distinct AusTender Contract Notice IDs. It must not be derived from the number of canonical relationships.
- `reportedValueAud` is the value printed on the contract notice. Summation describes reported notice value only; it is not actual expenditure, payment, supplier revenue, profit, savings or value for money.
- `reportedValueSharePercent` divides an entity or category's reported notice value by the included population total.
- `reportedValueHhi` and `noticeCountHhi` are Herfindahl-Hirschman indices on a 0–10,000 scale. They describe supplier concentration inside this source-defined population; they do not define a legal or economic market.
- `PROCURES_FROM` means that an official notice reports a contractual relationship. It does not establish lobbying, influence, endorsement, policy authorship, advice quality, performance or institutional capture.

## Query contract

`procurement-contracts` supports filters for canonical agency ID, canonical supplier ID, exact category label, contract start-date interval, active-on date and minimum or maximum reported notice value. Results are deterministically ordered and bounded to at most 2,000 records.

```bash
power-map/system/.venv/bin/power-map procurement-contracts \
  --database-url postgresql:///maw_aus_power_map \
  --agency ent-example \
  --start-date-from 2026-01-01 \
  --min-value-aud 100000 \
  --limit 200
```

`procurement-contract` returns one exact Contract Notice ID and its evidence:

```bash
power-map/system/.venv/bin/power-map procurement-contract \
  --database-url postgresql:///maw_aus_power_map \
  --contract-notice CN4163253
```

`procurement-reconciliation` independently re-parses the archived workbook and reconciles it to the ingest audit, canonical events and canonical relationships. `procurement-landscape-read-model` emits the versioned application payload.

## Filters and missingness

The source does not export row-level publish date despite using Publish Date to select the population. It also omits the consultancy indicator, amendment sequence, agency identifier, UNSPSC code, cancellation status, confidentiality fields, options and maximum end date. The contract preserves these fields as null where applicable; applications must not infer them.

Absence from this report is not evidence that an organisation has no other Commonwealth contracts or institutional relationships.

## Review boundary

The frozen `0.1.0` example is suitable for coworker review of metric definitions, aggregation rules, filters, evidence presentation and exclusion language. Any change to those semantics requires a new schema version and regenerated example. MCP activation remains a separate approval decision.
