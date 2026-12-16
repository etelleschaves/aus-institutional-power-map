# ACCC institutional profile — local pilot 0.1.0

**Released:** 3 October 2026  
**Evidence basis:** frozen 1 October 2026 snapshot  
**Mode:** standalone, offline, read-only

Open [the profile](index.html) directly in a browser. It embeds its validated data, styling and scripts and requires no server. Source links are deliberate reader navigation; local canonical-note links require the app's existing position in this vault.

The exact ACCC organisation ID yields 18 included `SON3751667` procurement notices and 18 relationships. There are no matching verified reform-context records under the audited rules or verified claims in the selected 2026 position corpus. These are corpus-bounded empty states, not assertions that ACCC lacks powers, activity or views elsewhere.

The distinct **ACCC Commission (decision-making body)** appears only as labelled non-canonical body-review context. Its 13 reviewed appointments retain one Chair, two Deputy Chairs, four Commissioners and six Associate members. The two held Commission rows remain excluded; their IDs are listed separately without accepted dates or canonical membership. No organisation–Commission parent edge is created or implied.

Select a notice to inspect its event, contractual relationship and supplier evidence. Expand a Commission appointment to inspect the original source cells, exact backing-note links and independent person/event/membership evidence. Declared terms do not guarantee actual tenure; source/review qualifications remain visible. Contract notice value is not actual expenditure. No contracts are attributed to individual members.

The [APRA pilot](../institutional-profile/index.html) and [appointments browser](../appointments-browser/index.html) remain unchanged. ACCC reuses APRA's existing CSS and pure display helpers at build time, but has its own bounded schema, model, adapter and UI. It is not a general institution engine, hosted route or new MCP operation.

## Reproduction

From the MAW-AUS vault root:

```sh
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.accc_institutional_profile
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.accc_institutional_profile --check
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m unittest discover -s power-map/system/tests -p test_accc_institutional_profile.py -v
node --test power-map/apps/accc-institutional-profile/tests/core.test.cjs
node power-map/apps/accc-institutional-profile/tests/browser.cjs /private/tmp/accc-profile-browser-review
```

The builder checks the successor approval, preserved APRA implementation and prior sealed packets, exact audited IDs and evidence, then validates the [strict schema](../../06-phase3/contracts/accc-institutional-profile.v0.1.0.schema.json). It produces [JSON](data/accc-profile.v0.1.0.json), HTML and a deterministic [build report](build-verification.json). It never connects to PostgreSQL or retrieves sources.

The browser acceptance requires Playwright and installed Chrome. It uses an isolated offline context; set `ACCC_PROFILE_CHROMIUM_PATH` if needed. Choose a fresh output directory for a later review and never overwrite the sealed packet. The [release checkpoint](../../06-phase3/accc-profile-release.2026-10-03/README.md) records the full test run and [P's agent-assisted review](../../06-phase3/accc-profile-release.2026-10-03/P_acceptance_review.md), distinct from user authorization and independent human sign-off.

The [APRA/ACCC reuse assessment](../../06-phase3/accc-profile-release.2026-10-03/Reusable_template_assessment.md) identifies shared components and institution-specific rules. A future shared renderer, new populations and fresh source research are not silently authorized by this release. Canonical writes, held-row releases, hosted registration, HTTP deployment and MCP activation remain outside scope.
