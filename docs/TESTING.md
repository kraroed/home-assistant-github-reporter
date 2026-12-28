# Testing strategy

## Current automated coverage

The initial test suite is under `tests/`:
- GitHub repository validation success, invalid token, public destination rejection, missing push permission, and unsafe repository path.
- Git branch and report-directory validation.
- Config flow calls the validator before creating a config entry.
- Options flow stores non-secret destination preferences.
- Integration setup does not invoke GitHub validation or contact GitHub.

These tests are authored but must not be described as passed until the exact commit runs in CI.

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

The HACS job is intentionally skipped while this repository remains private; this is an upstream validator limitation, not a successful HACS validation. Each PR must be validated at its exact head SHA. The current foundation PR head is `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9`; run `52380728107` has passed hassfest and is still running Python tests. Record workflow/run identifiers and individual job results in `CURRENT_STATUS.md`.

## Live test evidence
Record HA Core/OS versions, integration version/commit, destination visibility, explicitly enabled sources, exact action, upload result, and report schema version. Do not include credentials or actual private diagnostic contents in the public repository docs. Distinguish CI and mocked API tests from live Home Assistant behavior.
