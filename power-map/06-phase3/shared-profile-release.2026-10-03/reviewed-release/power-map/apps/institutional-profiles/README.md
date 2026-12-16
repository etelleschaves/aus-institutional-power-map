# Shared institutional profiles — local renderer 0.1.0

**Released:** 3 October 2026  
**Evidence basis:** frozen 1 October 2026 snapshot  
**Enabled adapters:** APRA and ACCC only

Open [the shared application](index.html) in a browser. Choose APRA or ACCC with the labelled selector. The page is completely offline and embeds its data, scripts and styles; external source links load only when deliberately followed. Canonical-note links require its existing location within the vault.

The default selection is APRA. The entry URL may specify `?institution=apra` or `?institution=accc`; an unsupported selector shows an error and no profile, with recovery through the selector. In-page selection is session-local and does not rewrite the entry URL or save a preference. Reloading returns to the URL's selected institution.

## Preserved evidence, shared presentation

| Selection | Historical relationships/events | Procurement notices/relationships | Reviewed separate-body appointments | Local holds excluded |
| --- | --- | --- | --- | --- |
| APRA | 2 / 2 | 10 / 10 | 4, Executive Board | 0 |
| ACCC | 0 / 0 under the audited rules | 18 / 18 | 13, Commission arrangement | 2 |

Both selected-2026-position sections report no verified claim for the exact organisation ID in that corpus. None of the empty sections establishes lack of powers, activity or views elsewhere. ACCC's six Associate members retain their distinct reviewed role; they are not treated as full commissioners.

The shared renderer handles identity, record-specific evidence, historical records, procurement search/inspection, empty sections, appointment cards and provenance. [Explicit adapters](adapters.json) supply each institution's section rules, body terminology, role warnings and held-row exclusions. Switching clears the old search, selected notice, historical cards, appointment details and local hold list. It never combines records or totals across institutions.

The [APRA pilot](../institutional-profile/index.html), [ACCC pilot](../accc-institutional-profile/index.html) and [appointments browser](../appointments-browser/index.html) remain unchanged. Their accepted data is retained **losslessly** inside the [shared envelope](data/profiles.v0.1.0.json); the [parity report](semantic-parity.json) verifies every payload field and reproduces each original model hash. This is presentation consolidation, not a new canonical graph or fresh extraction.

## Contract and build

The [strict envelope schema](../../06-phase3/contracts/institutional-profiles.v0.1.0.schema.json) restricts the application to these two adapters. Their original strict schemas are registered locally during validation, with no remote schema fetching. Full-payload hashes reject semantic changes that field-level validation alone would allow, including role flattening, date/value rewrites or altered source statuses.

The state model currently uses `observed_records` and `no_verified_records_in_scope` for these evaluated sections. Unsupported institutions/mechanisms are not assessed; they are not silently shown as zero. This implementation does not claim a universal institution engine or add adapters for other entity types.

From the MAW-AUS vault root:

```sh
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.institutional_profiles
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.institutional_profiles --check
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m unittest discover -s power-map/system/tests -p test_institutional_profiles.py -v
node --test power-map/apps/institutional-profiles/tests/core.test.cjs
node power-map/apps/institutional-profiles/tests/browser.cjs /private/tmp/shared-profiles-browser-review
```

The browser test requires Playwright and installed Chrome; set `PROFILES_CHROMIUM_PATH` if needed. Use a fresh review output directory and do not overwrite a sealed packet. The [release checkpoint](../../06-phase3/shared-profile-release.2026-10-03/README.md) records the full regression, both row-by-row browser ledgers and explicitly agent-assisted [P acceptance](../../06-phase3/shared-profile-release.2026-10-03/P_acceptance_review.md).

## Boundaries

Organisation/body references remain non-canonical context. Notice values are not expenditure; declared terms are not guaranteed tenure; open-ended historical records are not proof of current validity. There is no global date intersection, causal path, combined power score or exportable dossier.

No canonical data, held decision, source corpus or old release was changed. All 29 global review items remain open. The shared page is local only: no hosted registration, live HTTP integration, publication or MCP activation. Adding another institution requires separately reviewed scope/evidence and a successor contract, not a name added to the selector.
