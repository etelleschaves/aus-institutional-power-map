# APRA institutional profile — local pilot 0.1.0

**Released:** 3 October 2026  
**Evidence basis:** frozen 1 October 2026 snapshot  
**Mode:** standalone, offline, read-only; no database or service connection

Open [the profile](index.html) directly in a browser. The page embeds its validated read model, styling and scripts; it needs no server or package installation. External source links load only when the reader chooses to follow them. Canonical-note links require this application's existing location within the vault.

## What it answers

For APRA's exact canonical organisation ID, which reviewed historical reform records and included procurement notices are present, and what separately labelled Board-review context is available?

| Section | Included records | Interpretation boundary |
| --- | --- | --- |
| Identity | APRA organisation and its existing identifiers/evidence | Not the separate Executive Board arrangement; no new identifier |
| Historical reform | Two relationships and two explicitly linked events | 2021 reform context, not a 2026 policy stance |
| Procurement | Ten notices and ten relationships in the frozen `SON3751667` cohort | Contract dates are not publish dates; reported value is not expenditure |
| 2026 positions | Zero verified claims for APRA's exact ID in the selected corpus | Absence in this corpus does not establish that APRA has no view |
| Separate Board context | Four reviewed appointments to the distinct APRA Executive Board | Review metadata only; no canonical parent edge or transfer of powers/contracts to members |

Search procurement by CN, supplier, category or description, select a notice and expand its record-specific evidence. Board links focus the corresponding appointment card; each card retains original source cells, review caveats and exact canonical backing-note links. The [existing appointments browser](../appointments-browser/index.html) remains separate and unchanged.

Dates keep their original meanings. A missing end date does not prove current validity; a declared appointment term does not guarantee actual tenure. This page computes no cross-domain overlap, causal path or power score. It is not a complete institutional dossier or live register.

Six held appointment rows (18 open review items), two vacancies and 11 procurement source/review items remain excluded and unchanged. ACCC comparison, Treasury identity work, new parent predicates and population expansion are not part of this release.

## Reproduction and tests

From the MAW-AUS vault root, regenerate the application or check it without writing:

```sh
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.institutional_profile
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.institutional_profile --check
```

The builder checks the preserved approval, audit and frozen input hashes, reconciles exact IDs and backing records, validates the [strict contract](../../06-phase3/contracts/apra-institutional-profile.v0.1.0.schema.json), and produces [JSON](data/apra-profile.v0.1.0.json), HTML and a deterministic [build report](build-verification.json). It does not query PostgreSQL or retrieve sources.

```sh
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m unittest discover -s power-map/system/tests -p test_institutional_profile.py -v
node --test power-map/apps/institutional-profile/tests/core.test.cjs
node power-map/apps/institutional-profile/tests/browser.cjs /private/tmp/apra-profile-browser-review
```

The browser test requires Playwright and an installed Chrome, starts an isolated offline browser context, and writes screenshots and an acceptance report to the supplied output directory. Set `APRA_PROFILE_CHROMIUM_PATH` if Chrome is installed elsewhere. Use a fresh output directory for a new review; never overwrite the sealed release packet.

The [release checkpoint](../../06-phase3/apra-profile-release.2026-10-03/README.md) records 228 passing Python tests, 18 JavaScript tests and six browser scenario groups. The [P acceptance review](../../06-phase3/apra-profile-release.2026-10-03/P_acceptance_review.md) is explicitly agent-assisted, not independent human sign-off. The scope authorization and implementation acceptance are separate records.

MCP activation, live HTTP integration, hosted registration and publication remain paused. No canonical records or held decisions were changed.
