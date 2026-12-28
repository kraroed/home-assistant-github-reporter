# Testing strategy

## Current automated coverage

The initial test suite is under `tests/` and currently contains 24 tests:
- GitHub repository validation success, invalid token, public destination rejection, missing push permission, and unsafe repository path.
- Git branch and report-directory validation.
- Config flow calls the validator before creating a config entry.
- Config flow rejects an empty token without a network request.
- Options flow stores non-secret destination preferences.
- Integration setup does not invoke GitHub validation or contact GitHub.

Code commit `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9` passed all 24 tests in CI run `52380728107`; hassfest passed in the same run. HACS validation was skipped because the repository is private.

The CI test environment uses Python 3.14.11. `pytest-homeassistant-custom-component` resolved Home Assistant 2026.10.4 for that run, so the user's Home Assistant 2026.12.0 runtime is not yet validated. `tests/conftest.py` overrides the plugin's unrelated Bluetooth autouse fixture because the installed plugin expects a removed `habluetooth.util.recover_adapter` attribute; this integration has no Bluetooth dependency.

## Test layers
1. **Pure unit tests:** schema validation, normalization, deterministic serialization, redaction, limits, path validation, content hashing, duplicate detection, retry policy.
2. **Provider tests:** each HA data provider with missing, malformed, oversized, secret-bearing, and unexpected values.
3. **GitHub client tests:** mocked HTTP responses for success, create/update, auth/permission failures, 404, 409, 422, rate limits, 5xx, timeout, malformed response, and network loss.
4. **Config-flow tests:** setup, invalid token, repository visibility, reconfigure, disable, credential rotation, unload.
5. **Lifecycle tests:** HA startup with reporting disabled, scheduled callback, event trigger, unload during work, retry cancellation, duplicate trigger, restart recovery.
6. **Integration tests:** end-to-end sanitized report to a mocked GitHub API with exact allowed fields asserted.
7. **Live HA validation:** user-controlled install and configuration, initial no-upload behavior, explicit connection check, and first upload to a private test repository after approval.

## Mandatory privacy assertions
- Credentials never appear in serialized output, diagnostics, logs, exception text, or local delivery history.
- Unapproved source fields never appear in JSON or Markdown.
- Redaction happens before either output format is rendered.
- Oversize input is capped and omission metadata is accurate.
- Initial setup rejects public repositories.
- No report upload occurs on startup or merely from creating a config entry.
- A provider failure cannot bypass other provider validation or crash HA startup.
- GitHub outage cannot block unrelated HA operations.

## CI gates
The initial workflow defines:
- Python compile and pytest.
- Home Assistant hassfest.
- HACS integration validation when the repository is public; the upstream HACS action explicitly refuses private repositories.

The HACS job is intentionally skipped while this repository remains private; this is an upstream validator limitation, not a successful HACS validation. Each PR must be validated at its exact head SHA. Code commit `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9` passed 24 Python tests and hassfest in run `52380728107`. Record workflow/run identifiers and individual job results in `CURRENT_STATUS.md`.

## Live test evidence
Record HA Core/OS versions, integration version/commit, destination visibility, explicitly enabled sources, exact action, upload result, and report schema version. Do not include credentials or actual private diagnostic contents in the public repository docs. Distinguish CI and mocked API tests from live Home Assistant behavior.
