# Personal beta 4.3.2b1

## Status and boundaries

- Fork: `MicrosoftAzureAaron/kia_uvo`, branch `personal-beta`.
- Base: upstream `v4.3.1`, commit `1e560615febd627f47ef7891a15f232daef6049f`.
- Integration requirement remains `hyundai_kia_connect_api[image]==5.5.5`.
  No integration dependency or minimum Home Assistant version was upgraded.
- Latest source reviewed: `b826b40e4e24ab9c791e97b88b7b190d7bcd18c0`,
  whose API requirement is 5.7.0. Its `services.py` and `services.yaml` were
  identical to 4.3.1 before these changes.
- Local automated validation is complete. Deployment and the real seven-day
  observation period are **pending**; no soak-test success is claimed.
- Testing used fake identifiers and mocked coordinators, not an account, vehicle,
  live Home Assistant instance, or live vehicle command.
- No upstream issue or pull request was created. This is a limited-maintenance
  personal beta, not an upstream release.

## Independent changes

Each fix branch starts at the reviewed latest commit above and is independent of
the other fixes. The beta cherry-picks only these changes onto 4.3.1.

| Branch | Independent commit | Beta commit | Service tests with API 5.7.0 |
| --- | --- | --- | --- |
| `fix/validate-explicit-device-target` | `fe51c43` | `88e9d8c` | 10 passed |
| `fix/schedule-boolean-validation` | `4fba438` | `ccd74c3` | 41 passed |
| `fix/require-both-charge-limits` | `4c0a41e` | `7a4df55` | 11 passed |
| `fix/optional-schedule-time-defaults` | `a3e6061` | `9ab6b1f` | 6 passed |

1. An explicit device ID must match an active vehicle, even with one account and
   one vehicle. Missing, foreign, and stale device targets no longer silently
   select that vehicle. The existing single-vehicle shortcut is retained when
   `device_id` is omitted.
2. The registered scheduling service previously had no validation schema:
   nonempty strings such as `"false"` reached Python's `bool()` and became true.
   The six optional flags now use Home Assistant boolean validation. Native
   booleans, recognized boolean strings, omitted fields, and explicit nulls retain
   their intended meaning; unrecognized boolean values fail before dispatch.
3. Both `ac_limit` and `dc_limit` are required by the charge-limit service schema
   and its UI metadata. Missing or null limits produce native validation errors
   rather than a successful-looking no-op. Complete numeric/string requests still
   dispatch integer limits. Partial updates are not implemented or assumed safe.
4. Four optional scheduling time selectors no longer advertise boolean `false`
   defaults that `time.fromisoformat()` cannot parse. Omitted times remain
   unspecified. Existing manually authored calls must omit an unused time field
   rather than supply `false`.

The aggregate resolves the two service-schema registration edits into one mapping;
both validations remain active. No translation keys were added: validation errors
use Home Assistant's existing schema error handling.

## Automated evidence

Validated locally on Windows with Python 3.14.11, Home Assistant 2026.9.2,
pytest 9.1.1, pytest-asyncio 1.4.0, Ruff 0.17.7, and mypy 2.5.0. An isolated
repository-local `.venv` was used; no other environment was modified.

Dependency installation followed an initial native test attempt that failed with
missing pytest. Public-index uv installation failed TLS negotiation, including
with native certificate trust. System pip with the legacy resolver succeeded.
The package mirror did not offer the exact API versions, so API packages were
built from the official source tags without changing the integration manifest:

- 5.5.5: `67bee7da5de73cf1132f956f8f43b21fd19e1f1f`.
- 5.7.0: `5b20d00b3e4a861707697f84e446f442787aeebc`.

The environment was restored to API 5.5.5 for aggregate validation. The final
charge-schema branch was additionally tested with the exact 5.7.0 source on
`PYTHONPATH`. The other independent branches used the installed 5.7.0 package.

| Check | Observed result |
| --- | --- |
| New resolver tests against unchanged resolver | 3 failed, 5 passed |
| New boolean tests against unchanged registered service | 12 failed, 24 passed |
| New paired-limit tests against unchanged registered service | 4 failed, 2 passed |
| Optional-time defaults before metadata fix | 1 failed, 2 passed |
| Combined four service test files, API 5.5.5 | 53 passed |
| Full beta suite, API 5.5.5, UTF-8 mode | 326 passed; 7 deprecation warnings |
| Strict mypy, whole integration | No issues in 19 source files |
| Ruff lint and format, changed Python files | Passed |
| Dependency consistency (`pip check`) | No broken requirements |

Baseline service implementations were loaded unchanged in memory for the negative
resolver, boolean, and charge tests. All tests dispatched only to mocks.

The first full run without Windows UTF-8 mode had 325 passes and one failure in
`tests/scripts/test_release_notes.py::test_main_only_reads_bumps_since_last_stable_tag`.
That failure also reproduced on unmodified `v4.3.1`. Setting `PYTHONUTF8=1`
resolved it without changing unrelated release tooling.

Representative commands from the repository root:

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.test-sources\pytest-beta-final
.\.venv\Scripts\python.exe -m pytest tests\test_service_vehicle_resolution.py tests\test_service_schedule_booleans.py tests\test_service_charge_limits.py tests\test_service_time_parsing.py -q
.\.venv\Scripts\python.exe -m mypy --strict --ignore-missing-imports custom_components\kia_uvo
.\.venv\Scripts\python.exe -m ruff check custom_components\kia_uvo\services.py tests\test_service_vehicle_resolution.py tests\test_service_schedule_booleans.py tests\test_service_charge_limits.py tests\test_service_time_parsing.py
.\.venv\Scripts\python.exe -m ruff format --check custom_components\kia_uvo\services.py tests\test_service_vehicle_resolution.py tests\test_service_schedule_booleans.py tests\test_service_charge_limits.py tests\test_service_time_parsing.py
python -m pip --python .venv\Scripts\python.exe check
git diff --check
```

Independent-branch service counts above come from selecting each branch and
passing all its `tests\test_service*.py` files to pytest. Strict mypy also passed
on each independent branch. Fork Actions execution is not claimed as evidence.

## Pending seven-day observation

Before any deployment, the operator should back up the existing integration and
record the intended commit. Deployment itself is outside these local tests.
The deliverable is only `custom_components\kia_uvo`; do not copy the repository's
environment, test sources, caches, or credentials into Home Assistant.

Once separately approved and deployed, record the actual start/end dates and
observe normal existing usage for seven consecutive days:

- Confirm startup/version and unchanged dependency, account, polling, and refresh
  settings. These fixes do not change existing refresh behavior.
- Track authentication failures, coordinator errors, entity availability,
  unexpected service errors, and Home Assistant stability.
- Do not invoke vehicle-control services as a test or infer physical behavior from
  mocked tests. Existing polling/refresh can still contact a vehicle as configured.
- Keep any observations private; publish only sanitized summaries without VINs,
  identifiers, account information, locations, tokens, or raw diagnostics.
- Stop and roll back on a regression. If changes are needed, restart the
  observation window after the new version is installed.

Acceptance requires actual dated observations, no attributable regression, and an
explicit review. The initial local tests did not start that period.

### Separately deployed beta record

- Pinned installed source: `f93e1173f2d684cbbbc43c7e13bcd351fb09eef2`,
  integration `4.3.2b1`, retaining API dependency `5.5.5`.
- All 19 component modules imported successfully in the actual HA 2026.12.3
  runtime before activation, without creating an HA instance or sending commands.
- Component files were swapped while HA was stopped, after private backups.
  HA restarted at **2026-12-23 23:08:39 UTC**.
- Conservative observation start: **2026-12-23 23:09:32 UTC**; the entry was
  loaded and existing config-entry/entity/device identities, user settings and
  stored options matched the pre-beta snapshot.
- No vehicle-control commands were sent. Normal existing polling is unchanged.
- This is a manual pinned beta; Marketplace still associates the component with
  upstream, and a manager update can overwrite it. No config entry was deleted.
- Earliest possible full 168-hour endpoint: **2026-12-30 23:09:32 UTC**,
  subject to uninterrupted observation of this build.
- Actual end, live service-path evidence, elapsed reliability result and human
  review remain **PENDING**. No upstream PR has been submitted.

## Deferred and out of scope

All four listed integration candidates were addressed. Library-level scheduling
endpoint behavior, region/vehicle-specific semantics, telemetry/entity creation,
partial charge-limit updates, and broader malformed-time input validation remain
out of scope. These tests do not establish that a cloud endpoint changes a real
vehicle's schedule or charging settings.

The bounded duplicate review found earlier resolver work that retained the
single-vehicle shortcut, and a distinct departure-switch/library scheduling
report. Neither is represented here as evidence of a newly confirmed vehicle
behavior or as justification to change the API dependency.

## Rollback

Restore the backed-up `custom_components\kia_uvo` directory from 4.3.1, then
restart Home Assistant under the operator's separate deployment procedure.
Confirm version 4.3.1 and API 5.5.5. No configuration migration or dependency
downgrade is introduced by this beta. A normal HACS/upstream update can overwrite
this personal beta, so review updates before applying them.
