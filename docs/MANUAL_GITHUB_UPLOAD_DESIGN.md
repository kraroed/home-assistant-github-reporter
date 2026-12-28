# Manual GitHub report upload — design proposal

**Status:** design only; not implemented. This document is a separate milestone from the local-only `github_reporter.generate_report` service in PR #6. It authorizes no GitHub write, Home Assistant installation, configuration change, restart, or live test.

## 1. Goal and boundaries

Add one explicit Home Assistant action that uploads a report the user has already generated and reviewed locally. Upload must remain independent from report generation:

- `github_reporter.generate_report` remains local-only. It must never call GitHub, read destination credentials, or persist its response.
- Proposed `github_reporter.upload_report` accepts a report document supplied by the caller, validates it again, and performs one narrowly scoped GitHub Contents API write.
- The upload action must not invoke the report builder or call the local generation action internally.
- No automatic upload during setup, startup, reload, scheduled work, event handling, retries, or background tasks.
- No report upload occurs as part of this design phase. Implementation requires a separate explicit approval after this design is reviewed.

The first upload version supports only the existing schema-v1 Core metadata report. It does not expand the data collected by the reporter.

## 2. Recommended user workflow

1. An administrator invokes `github_reporter.generate_report`.
2. Home Assistant returns the JSON-native schema-v1 report. The user inspects it locally.
3. The administrator invokes `github_reporter.upload_report`, selects one configured GitHub Reporter destination, and supplies the reviewed report JSON.
4. The integration validates the supplied JSON from scratch, resolves destination settings from the selected config entry, and uploads only if every check passes.
5. The action returns upload metadata (destination, branch, path, report ID, and commit/content identifiers), never the report body or credential.

The report should be supplied as a JSON-native object, not a serialized text field. This matches the response type returned by `generate_report`, avoids an unnecessary encode/decode round trip, and lets the upload handler use the existing strict object validator and deterministic serializer. The service schema should require `report` to be a dictionary and the `services.yaml` UI should use Home Assistant's object selector; the handler remains authoritative and rejects unknown or malformed nested keys. Passing the response directly through a script is technically possible but must not be the documented default, because the intended workflow includes local inspection before a separate explicit upload action. The first version must not add a hidden “generate then upload” shortcut.

## 3. Proposed action contract

**Domain/action:** `github_reporter.upload_report`

**Response mode:** `SupportsResponse.ONLY`

**Access:** administrator-only. Use Home Assistant's administrator action registration helper. Because that helper permits context-free system/automation calls by design, the upload handler should additionally evaluate whether a user context is present and reject context-free invocations if the supported Core APIs permit that policy consistently. This is a proposed stricter upload boundary; it must be tested against both supported Core versions before implementation. Do not claim the helper alone blocks every automation/system caller.

**Inputs:**

| Field | Required | Contract |
|---|---:|---|
| `destination` | Yes | Home Assistant `config_entry` selector filtered to integration `github_reporter`; resolves to one config-entry ID. |
| `report` | Yes | JSON-native object from the local report response, presented with Home Assistant's object selector and validated against the closed schema-v1 contract. |

No input may override owner, repository, branch, report directory, API host, token, path, commit message, or permission scope. Those values come only from the selected, loaded config entry and its options. The handler must re-check the entry's domain and state; the UI selector is not a security boundary.

Illustrative `services.yaml` selectors (final schema must be validated by the integration's service registration and HA service UI):

```yaml
upload_report:
  name: Upload report
  description: Upload a previously generated and reviewed schema-v1 report to one configured private GitHub repository.
  fields:
    destination:
      required: true
      selector:
        config_entry:
          integration: github_reporter
    report:
      required: true
      selector:
        object: {}
```

The Python service schema should independently require exactly `destination` and `report`, validate the destination as a string config-entry ID, and require `report` to be a dictionary. The object selector is for user input ergonomics only; it does not replace runtime validation.

The destination selector avoids ambiguity when multiple repository config entries exist. Source inspection of Home Assistant Core tags `2026.11.0` and `2026.12.4` confirms `selector.ConfigEntrySelector` exists, accepts an optional `integration` filter, and validates the selected value as a string config-entry ID. This confirms the Core-side selector contract; the frontend presentation of multiple entry titles still needs a UI-level check before implementation.

## 4. Report validation and payload handling

- Reject a missing or non-dictionary report input before any network access.
- Validate the complete JSON-native object using the existing schema-v1 runtime validator; its exact-key checks reject extra fields and its bounded list/string/count checks constrain the accepted structure.
- Re-serialize using the existing deterministic UTF-8 serializer before any network access; the final encoded bytes must remain within the existing 256 KiB limit.
- Do not accept a serialized string, YAML, or arbitrary object type in this first version. Reject unknown keys, invalid UUID/timestamp/version values, unknown source/status/reason values, and invalid omission counts.
- Upload exactly the canonical serialized bytes. Never upload a caller-provided serialized representation.
- Accept only a JSON-native `dict` as the report value; the existing exact-key validator defines the complete allowed shape. Do not coerce arbitrary Python objects or Home Assistant objects into JSON.
- Do not enrich, redact, or silently modify a valid report in the upload handler. Schema v1 is already closed and contains no free text. Future text-bearing schemas require a separate privacy design.
- Preserve the report's original UUIDv4 and UTC `generated_at`; do not generate a new report during upload.

The action must not access the report builder, metadata adapter, entity registry, device registry, state machine, configuration YAML, logs, recorder, or any other HA source.

## 5. Destination and credential rules

- Support private GitHub repositories only for this first upload milestone, matching the existing config-flow contract.
- Resolve owner/repository, token, branch, and report-directory settings exclusively from the selected config entry.
- Require the entry to belong to `github_reporter`, be loaded and usable, and contain the expected validated fields.
- Keep the API host fixed to `https://api.github.com`; do not accept arbitrary URLs or hosts.
- Use Home Assistant's shared aiohttp session, bounded request timeouts, and normal integration async lifecycle.
- Send the token only in the Authorization header over HTTPS. Never put it in a URL, report, response, exception text, or logs.
- Request only fine-grained token **Contents: write** on the selected repository. Do not request Workflows, administration, issues, pull requests, or other permissions.
- The existing read-only config-flow `permissions.push` check proves account-level push access, not that the fine-grained token has Contents: write. Do not add a test-file write or other preflight mutation. The first actual, user-requested report upload is the permission test; handle insufficient scope safely. The existing config flow stores the repository token in config-entry data and stores branch/report-directory preferences in options; the proposed action can use those existing fields without a config-flow change.
- Never silently switch repositories, branches, tokens, accounts, or public/private visibility.

GitHub's Contents API documentation states that fine-grained personal access tokens and GitHub App tokens can use the create/update endpoint with repository Contents: write. The Workflows permission is separately required when modifying workflow files; the reporter must never touch those paths. See [GitHub Contents API](https://docs.github.com/en/rest/repos/contents) and [fine-grained token guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

## 6. File path and write strategy

Use a create-only, one-file-per-report layout under the configured report directory:

`<report_directory>/v1/YYYY/MM/DD/<report_id>.json`

- Derive the date from the report's validated UTC `generated_at`.
- Use the validated UUIDv4 `report_id` as the filename.
- Normalize and validate the configured root directory before joining segments. The existing `is_valid_report_directory` already rejects empty/overlong roots, absolute paths, trailing separators, invalid segments, `.` and `..`; reuse it and add path-join containment tests. Reject encoded traversal, backslashes, empty generated segments, and any path outside the dedicated report root.
- Do not allow the report JSON to select its own destination path.
- Do not write to `.github/`, workflow files, source code, or any path outside the dedicated report directory.
- Use the GitHub REST Contents API create/update endpoint in create-only mode: send no existing-file `sha`. Never overwrite an existing report.
- Serialize concurrent writes for the same destination/path within the integration. A unique report ID makes ordinary path collisions extraordinarily unlikely, but collision handling must still be safe.

A repeated upload of the same report should be idempotent. If GitHub reports that the path already exists, or the client cannot determine whether a timed-out request committed, perform at most one bounded read of that exact path and compare its decoded bytes with the canonical payload:

- Exact byte match: return an “already present / verified” result; do not write again.
- Different content: return a conflict/integrity error; never fetch a SHA and overwrite.
- Unable to verify: return an outcome-unknown error and require the user to retry manually. A later retry repeats the same create-only/idempotency check.

This avoids duplicate commits after an ambiguous network outcome without introducing a local report database or update semantics. The Contents API documents create/update behavior and conflict/validation responses; the implementation must test the exact status/body variants it relies on.

## 7. Failure behavior

All failures must be bounded, safe, and visible to the user:

| Condition | Required behavior |
|---|---|
| Invalid or oversized report | Reject before network access. |
| Destination missing, unloaded, disabled, or wrong domain | Reject before network access. |
| Missing/revoked token or insufficient Contents permission | Return a generic actionable authentication/permission error; do not retry automatically. |
| Rate limit | Respect GitHub rate-limit metadata; do not create a background retry. Tell the user when a manual retry is reasonable. |
| Network timeout / connection loss / 5xx after write may have started | Verify the exact deterministic path once; report verified, conflict, or unknown outcome. |
| Existing path with identical bytes | Treat as already uploaded; no write. |
| Existing path with different bytes | Fail closed; never overwrite. |
| Invalid/unexpected GitHub response | Fail closed; do not claim success. |

Do not log request headers, tokens, report JSON, or raw server response bodies. Log only bounded operational categories and correlation-safe metadata. Do not include credentials or report content in raised exceptions. No automatic retry loop, retry queue, local history, cache, or persistent copy is part of this milestone.

## 8. Success response

Return a small JSON-native response with a fixed key allowlist, for example:

- `status`: `uploaded` or `already_present`
- `report_id`
- `destination`: owner/repository label
- `branch`
- `path`
- `content_sha`
- `commit_sha` when supplied by GitHub

Do not return the report content, token, authorization headers, arbitrary GitHub response fields, or a raw exception. The response must not imply that the user has independently reviewed the report; review occurs before the action is invoked.

## 9. Privacy and user transparency

- Keep schema v1 unchanged and Core-metadata-only.
- Show the selected private repository and branch in the action's result.
- Keep report contents out of logs and persistent HA state.
- No local file writes, upload history, sensors, notifications, dashboard, or retention mechanism.
- No automatic trigger, schedule, polling, retry, or upload on setup/startup/reload.
- A report already committed to GitHub is retained according to repository history and user repository policy; deleting it later is a separate user action.
- Never make public-repository support implicit. It requires a separate explicit design and irreversible-disclosure acknowledgement.

## 10. Testing and acceptance gates

### Pure unit tests
- Strict JSON parsing, duplicate-key rejection, schema-v1 allowlist, UUID/timestamp validation, and 256 KiB canonical byte cap.
- Oversized input rejected before parse/network.
- Path generation from validated UTC timestamp and UUID.
- Path traversal and branch/path confusion rejection.
- Exact success-response allowlist; no report body or credential leakage.

### Home Assistant service tests
- Action is registered once across multiple config entries and removed after final unload.
- Config-entry selector is restricted to this integration; handler independently checks the selected entry.
- Non-admin and context-free calls are rejected if the proposed user-context-only rule is adopted.
- The handler never calls the report builder or metadata adapter.
- Invalid reports and invalid destinations cause zero HTTP requests.
- Multiple configured destinations resolve only the explicitly selected one.
- No upload during setup, startup, reload, or local `generate_report` invocation.

### Mocked GitHub API tests
- New file returns a validated created result.
- Fine-grained permission failure, 401/403, 404, 409, 422, 429, 5xx, malformed JSON, timeout, and connection reset.
- Timeout after server-side commit is recovered by exact-path read and byte comparison.
- Existing identical content is idempotent; different content is never overwritten.
- Parallel same-path attempts are serialized.
- Assert fixed API host, expected Contents endpoint, token header only, no Workflows permission/path, bounded timeouts, and no secret/report logging.

### CI and live validation
- Run the complete Python test matrix on HA Core 2026.11.0 and 2026.12.4, plus Home Assistant validation.
- Record exact-head CI. HACS remains skipped while the repository is private and must not be reported as passed.
- Do not use a real GitHub write in CI.
- A live private test-repository upload is a separate explicit user approval gate after implementation and automated tests pass. No live HA installation, config change, restart, token test write, or report upload is authorized by this design.

## 11. Open design decisions before implementation

1. The Core-side `config_entry` selector contract is confirmed in Core 2026.11.0 and 2026.12.4; verify frontend display of entry titles and filter behavior in the service UI.
2. Require a non-null user context and rely on the admin helper to reject non-admin users. The helper explicitly permits context-free calls, so the upload handler must reject missing `context.user_id`; determine whether parent-context checks are needed to prevent admin-context automation/script invocation without blocking an intentional UI-triggered workflow.
3. Use a JSON-native object input with Home Assistant's object selector; verify the UI's ability to enter/paste nested schema-v1 data and retain strict runtime validation. Do not use a serialized JSON string as the default contract.
4. Confirm the GitHub Contents API's exact existing-path and ambiguous-timeout response behavior with mocked fixtures based on current official documentation.
5. Decide whether the first upload result should include a browser URL or only the repository/path/commit identifiers.
6. Reuse the existing report-directory default (`home-assistant-reports`) and existing options; no config-flow change is expected.

## References

- [GitHub REST — Repository contents](https://docs.github.com/en/rest/repos/contents)
- [GitHub — Managing fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [Home Assistant — Actions in integrations](https://developers.home-assistant.io/docs/core/integration/actions/)
- [Home Assistant — Action response data in automations and scripts](https://www.home-assistant.io/docs/automation/action)
- [Home Assistant Core — config-entry selector implementation](https://github.com/home-assistant/core/blob/dev/homeassistant/helpers/selector.py)


## 12. Source-level compatibility findings (2026-12-28)

- Inspected Home Assistant Core `homeassistant/helpers/selector.py` at tags `2026.11.0` and `2026.12.4`: both define `ConfigEntrySelector`, support the `integration` filter, and validate a selected config-entry ID as a string. The Core-side selector contract is confirmed; frontend display behavior remains to be checked.
- Inspected `homeassistant/helpers/service.py` at both tags: `async_register_admin_service` checks the caller's user when `context.user_id` is present and rejects unknown/non-admin users, but intentionally skips the check when `user_id` is absent. Therefore upload must explicitly reject a missing user context if context-free system/automation calls are to be disallowed. Admin-context automation/script calls remain an open policy/compatibility question; do not claim the helper alone enforces UI-only execution.
- Inspected the existing integration config flow: destination owner/repository/token are in config-entry data; branch and report directory are in options. The current report directory default is `home-assistant-reports`; existing `is_valid_report_directory` rejects unsafe root segments. Reuse these contracts rather than adding new settings.
- Inspected the existing `report.py`: `validate_report` enforces exact keys, UUIDv4, UTC timestamp, bounded versions and arrays, and closed source/reason enums; `serialize_report` validates again and enforces the 262,144-byte ceiling. A JSON-native object input is the better fit than requiring the user to paste a JSON string; use the existing validator and serializer rather than duplicate validation.
