# Testing strategy

**Status:** strategy only; test suite and CI are not yet implemented.

## Test layers
1. **Pure unit tests:** schema validation, normalization, deterministic serialization, redaction, limits, path validation, content hashing, duplicate detection, retry policy.
2. **Provider tests:** each HA data provider with missing, malformed, oversized, secret-bearing, and unexpected values.
3. **GitHub client tests:** mocked HTTP responses for success, create/update, auth/permission failures, 404, 409, 422, rate limits, 5xx, timeout, malformed response, and network loss.
4. **Config-flow tests:** setup, invalid token, repository visibility, public warning acknowledgement, reconfigure, disable, credential rotation, unload.
5. **Lifecycle tests:** HA startup with reporting disabled, scheduled callback, event trigger, unload during work, retry cancellation, duplicate trigger, restart recovery.
6. **Integration tests:** end-to-end sanitized report to a mocked GitHub API with exact allowed fields asserted.
7. **Live HA validation:** user-controlled install and configuration, initial disabled state, explicit connection check, and first upload to a private test repository after approval.

## Mandatory privacy assertions
- Credentials never appear in serialized output, diagnostics, logs, exception text, or local delivery history.
- Unapproved source fields never appear in JSON or Markdown.
- Redaction happens before either output format is rendered.
- Oversize input is capped and omission metadata is accurate.
- Public repository destination cannot be enabled without explicit acknowledgement.
- No report upload occurs on startup or merely from creating a config entry.
- A provider failure cannot bypass other provider validation or crash HA startup.
- GitHub outage cannot block unrelated HA operations.

## CI gates
Intended workflow gates:
- Python syntax and unit tests.
- Home Assistant hassfest.
- HACS validation.
- Optional type/lint checks after baseline is established.

Each PR must be validated at its exact head SHA. Record workflow/run identifiers and individual job results in `CURRENT_STATUS.md`.

## Live test evidence
Record HA Core/OS versions, integration version/commit, destination visibility, explicitly enabled sources, exact action, upload result, and report schema version. Do not include credentials or actual private diagnostic contents in the public repository docs. Distinguish CI and mocked API tests from live Home Assistant behavior.
