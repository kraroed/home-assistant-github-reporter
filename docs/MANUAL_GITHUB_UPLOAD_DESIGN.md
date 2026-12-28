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

The report must be supplied as JSON text to preserve the boundary between the two actions. A script may pass response data between actions, but that would bypass the human inspection step; it should not be the documented default workflow. The first version should not add a hidden “generate then upload” shortcut.

## 3. Proposed action contract

**Domain/action:** `github_reporter.upload_report`

**Response mode:** `SupportsResponse.ONLY`

**Access:** administrator-only. Use Home Assistant's administrator action registration helper. Because that helper permits context-free system/automation calls by design, the upload handler should additionally evaluate whether a user context is present and reject context-free invocations if the supported Core APIs permit that policy consistently. This is a proposed stricter upload boundary; it must be tested against both supported Core versions before implementation. Do not claim the helper alone blocks every automation/system caller.

**Inputs:**

| Field | Required | Contract |
|---|---:|---|
| `destination` | Yes | Home Assistant `config_entry` selector filtered to integration `github_reporter`; resolves to one config-entry ID. |
| `report_json` | Yes | Serialized JSON text from the local report response; bounded before parsing and validated against schema v1. |

No input may override owner, repository, branch, report directory, API host, token, path, commit message, or permission scope. Those values come only from the selected, loaded config entry and its options. The handler must re-check the entry's domain and state; the UI selector is not a security boundary.

The destination selector avoids ambiguity when multiple repository config entries exist. Home Assistant's selector implementation includes a config-entry selector with an integration filter. Confirm its exact availability and UI behavior on Core 2026.11.0 and 2026.12.4 before implementation.

## 4. Report validation and payload handling

- Reject a missing, non-string, oversized, malformed, or non-UTF-8 report input.
- Apply an early input-size bound to avoid parsing arbitrarily large service data.
- Parse JSON with duplicate-object-key rejection.
- Validate the complete document using the existing schema-v1 runtime validator. Reject unknown keys, invalid UUID/timestamp/version values, unknown source/status/reason values, and invalid omission counts.
- Re-serialize using the existing deterministic UTF-8 serializer. The final encoded bytes must remain within the existing 256 KiB limit.
- Upload exactly those canonical serialized bytes. Never upload the original caller string without validation and canonicalization.
- Do not accept report fields from a free-form mapping or serialize Home Assistant objects.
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
- The existing read-only config-flow `permissions.push` check proves account-level push access, not that the fine-grained token has Contents: write. Do not add a test-file write or other preflight mutation. The first actual, user-requested report upload is the permission test; handle insufficient scope safely.
- Never silently switch repositories, branches, tokens, accounts, or public/private visibility.

GitHub's Contents API documentation states that fine-grained personal access tokens and GitHub App tokens can use the create/update endpoint with repository Contents: write. The Workflows permission is separately required when modifying workflow files; the reporter must never touch those paths. See [GitHub Contents API](https://docs.github.com/en/rest/repos/contents) and [fine-grained token guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

## 6. File path and write strategy

Use a create-only, one-file-per-report layout under the configured report directory:

`<report_directory>/v1/YYYY/MM/DD/<report_id>.json`

- Derive the date from the report's validated UTC `generated_at`.
- Use the validated UUIDv4 `report_id` as the filename.
- Normalize and validate the configured root directory before joining segments. Reject absolute paths, dot segments, encoded traversal, backslashes, empty segments, and any path outside the dedicated report root.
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

1. Confirm the `config_entry` selector works as expected in the minimum/current Core versions and presents destination titles clearly.
2. Confirm the safest way to require a user-context administrator for upload while preserving the desired manual UI workflow; the existing admin helper alone permits context-free system/automation calls.
3. Confirm the action schema can accept a bounded JSON string conveniently in the supported UI, or choose a structured object selector with equivalent strict validation.
4. Confirm the GitHub Contents API's exact existing-path and ambiguous-timeout response behavior with mocked fixtures based on current official documentation.
5. Decide whether the first upload result should include a browser URL or only the repository/path/commit identifiers.
6. Confirm the existing configured report directory default and whether any options-flow change is necessary; prefer no config-flow changes.

## References

- [GitHub REST — Repository contents](https://docs.github.com/en/rest/repos/contents)
- [GitHub — Managing fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [Home Assistant — Actions in integrations](https://developers.home-assistant.io/docs/core/integration/actions/)
- [Home Assistant — Action response data in automations and scripts](https://www.home-assistant.io/docs/automation/action)
- [Home Assistant Core — config-entry selector implementation](https://github.com/home-assistant/core/blob/dev/homeassistant/helpers/selector.py)
