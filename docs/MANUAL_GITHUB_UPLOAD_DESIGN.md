> **Implementation follow-up — 2026-12-28:** The design was approved and the initial `github_reporter.upload_report` implementation is now on PR #7. See [MANUAL_GITHUB_UPLOAD.md](MANUAL_GITHUB_UPLOAD.md) for the implemented service and current test/validation status. The historical design below records the decisions that guided implementation; statements below describing the uploader as not yet implemented are historical. No live Home Assistant change or real GitHub report write has occurred.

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

**Access:** authenticated-administrator-only. Use Home Assistant's administrator service registration helper and explicitly reject calls whose `context.user_id` is missing. The helper validates that a supplied user exists and is an administrator, but intentionally skips its check for a missing user ID. This policy does not distinguish direct service UI calls from scripts deliberately started by an authenticated administrator; do not claim UI-only enforcement.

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
- Re-serialize using the existing deterministic UTF-8 serializer before any network access; the final encoded bytes must remain within the existing 256 KiB limit. The service receives an already-parsed JSON-native object, so the integration cannot claim to reject the original request body before Home Assistant parses it. Enforce the canonical serialized-byte ceiling before opening any network request.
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

GitHub's Contents API documentation states that fine-grained personal access tokens and GitHub App tokens can use the create/update endpoint with repository Contents: write. The Workflows permission is separately required when modifying workflow files; the reporter must never touch those paths. The documented response codes include 200 (OK), 201 (Created), 404 (not found), 409 (conflict), and 422 (validation failed or endpoint spammed). The documentation does not promise one unique status/body for the specific case of a create-only PUT against an existing path, so implementation must not hard-code an unverified duplicate-file response assumption. See [GitHub Contents API](https://docs.github.com/en/rest/repos/contents) and [fine-grained token guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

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
- Canonical serialized payload exceeding 256 KiB is rejected before network access (the service input has already been parsed by Home Assistant).
- Path generation from validated UTC timestamp and UUID.
- Path traversal and branch/path confusion rejection.
- Exact success-response allowlist; no report body or credential leakage.

### Home Assistant service tests
- Action is registered once across multiple config entries and removed after final unload.
- Config-entry selector is restricted to this integration; handler independently checks the selected entry.
- Non-admin calls are rejected by the administrator helper; context-free calls are rejected by the handler's explicit missing-user check. Authenticated administrator-started scripts may inherit the administrator context and are not claimed to be blocked.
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

1. The Core-side `config_entry` selector contract and documented frontend behavior are confirmed: the selector filters entries by integration and returns one config-entry ID. A real UI check is still required to confirm the displayed labels for multiple configured entries on the user's installed Core/frontend build.
2. Require a non-null admin user context. The admin helper alone permits context-free calls. Do not treat `parent_id` as a reliable direct-UI discriminator: Home Assistant's frontend can start a script with an admin user context, and the script runner propagates that same context to its service actions. The supported contract should be admin-authorized, user-originated invocation, not direct-service-UI-only. Triggered/context-free automation calls must be tested and rejected when they lack an authenticated user context.
3. Use a JSON-native object input with Home Assistant's object selector. Without `fields`, the documented selector is a YAML editor with syntax highlighting and accepts arbitrary YAML values; JSON-formatted report text is valid YAML input. Validate the pasted value as a dictionary and run the strict schema-v1 validator/serializer. A phone UI paste/edit check is still required. Do not use a serialized JSON string selector as the default contract.
4. Confirm the GitHub Contents API's exact existing-path and ambiguous-timeout response behavior with mocked fixtures based on current official documentation.
5. Resolved: omit a browser URL from the first upload result; return only the fixed metadata allowlist (destination, branch, path, report ID, content SHA, and commit SHA when available).
6. Reuse the existing report-directory default (`home-assistant-reports`) and existing options; no config-flow change is expected.

## References

- [GitHub REST — Repository contents](https://docs.github.com/en/rest/repos/contents)
- [GitHub — Managing fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [Home Assistant — Actions in integrations](https://developers.home-assistant.io/docs/core/integration/actions/)
- [Home Assistant — Action response data in automations and scripts](https://www.home-assistant.io/docs/automation/action)
- [Home Assistant Core — config-entry selector implementation](https://github.com/home-assistant/core/blob/dev/homeassistant/helpers/selector.py)


## 12. Source-level compatibility findings (2026-12-28)

- Inspected Home Assistant Core `homeassistant/helpers/selector.py` at tags `2026.11.0` and `2026.12.4`: both define `ConfigEntrySelector`, support the `integration` filter, and validate a selected config-entry ID as a string. The Core-side selector contract is confirmed; frontend display behavior remains to be checked.
- Inspected `homeassistant/helpers/service.py` at both tags: `async_register_admin_service` checks the caller's user when `context.user_id` is present and rejects unknown/non-admin users, but intentionally skips the check when `user_id` is absent. Upload must explicitly reject a missing user context. Admin-context scripts started by an authenticated administrator may retain that context; the supported contract is authenticated administrator authorization, not UI-only execution.
- Inspected the existing integration config flow: destination owner/repository/token are in config-entry data; branch and report directory are in options. The current report directory default is `home-assistant-reports`; existing `is_valid_report_directory` rejects unsafe root segments. Reuse these contracts rather than adding new settings.
- Inspected the existing `report.py`: `validate_report` enforces exact keys, UUIDv4, UTC timestamp, bounded versions and arrays, and closed source/reason enums; `serialize_report` validates again and enforces the 262,144-byte ceiling. A JSON-native object input is the better fit than requiring the user to paste a JSON string; use the existing validator and serializer rather than duplicate validation.


## 13. Frontend selector and service-context review (2026-12-28)

### Selector UI contract

- Home Assistant's current selector documentation (shown as Core 2026.12.4) confirms that `config_entry` presents a configuration-entry picker, returns the selected entry ID, and supports an `integration` filter. This supports the proposed `config_entry: { integration: github_reporter }` field for selecting one destination.
- The `object` selector documentation confirms that an unconfigured object selector accepts YAML in a syntax-highlighted editor and returns the entered data; when `fields` are supplied, it renders a structured form instead. The schema-v1 report is nested and closed, so the initial proposal keeps the simpler YAML editor rather than attempting to duplicate the full report schema as UI fields. JSON syntax is valid YAML, allowing the locally reviewed JSON report to be pasted without a JSON-to-YAML conversion step.
- The documentation establishes selector capabilities, not the exact visual layout on this user's phone. Before implementation/live use, test the service editor on the supported Home Assistant frontend: two configured destinations must be distinguishable, the picker must return the intended entry ID, and the report editor must accept/preserve a complete schema-v1 JSON object when pasted from the local generation response. If the mobile editor is impractical, revisit a dedicated review/transfer UX rather than weakening validation.

### Service context and execution boundary

- Inspected Home Assistant Core 2026.12.4 `Context`: it carries `user_id`, `parent_id`, and `origin_event`. The admin service wrapper checks the referenced user when `user_id` is set and rejects unknown/non-admin users, but it does not reject a missing user ID.
- Therefore the upload handler must explicitly reject a missing user context in addition to using `async_register_admin_service`. This prevents context-free system calls from bypassing the intended human authorization gate.
- A non-null admin `user_id` does not prove that the action was called directly from the service UI. Core's WebSocket script-run path creates a user context for the authenticated frontend user and passes that context into `Script.async_run`; the script runner then reuses its context when calling each service action. Therefore a manually launched script can call the upload action with the same admin `user_id` and no `parent_id`, defeating a `parent_id is None` UI-only guard.
- The honest supported contract is admin-authorized, user-originated invocation, not direct-service-UI-only. Require a non-null authenticated admin `user_id` and use the admin helper; do not add a `parent_id` check as a claimed UI-only discriminator. Test trigger-originated and context-free automation calls to ensure they lack an authenticated user context and are rejected. If an administrator deliberately starts a script/automation from the frontend, its action may inherit that administrator context; document that as a user-originated invocation rather than claiming it is impossible.
- Keep the integration itself free of schedules, triggers, background tasks, retries, and automatic generate+upload behavior. Do not claim the service technically prevents all user-authored automations from invoking it.

### Remaining gates

1. Confirm multiple-entry labels and the YAML object editor on the user's actual mobile Home Assistant frontend.
2. Add automated context tests for direct user service calls, non-admin calls, context-free calls, frontend-started scripts, manual automation runs, and trigger-originated automation calls across both supported Core versions.
3. Enforce non-null authenticated admin context; do not use `parent_id` as a UI-only guard because frontend-started scripts propagate the same context.
4. Continue mocked Contents API response/timeout contract review. No real GitHub write or live HA change is authorized.

Additional references:
- [Home Assistant selector documentation — config entry selector](https://www.home-assistant.io/docs/blueprint/selectors/#config-entry-selector)
- [Home Assistant selector documentation — object selector](https://www.home-assistant.io/docs/blueprint/selectors/#object-selector)

## 14. GitHub Contents API response-contract review (2026-12-28)

- The current official Contents API reference confirms the endpoint supports fine-grained personal access tokens with repository `Contents: write`; it lists `200`, `201`, `404`, `409`, and `422` response statuses. It documents `409` as conflict and `422` as validation failure or endpoint spammed. The documentation does not specify the exact response body/status for a create-only request where the target file already exists but no `sha` is supplied.
- Therefore the implementation must not assume that an existing-path attempt always returns `409`, nor treat every `422` as proof that the path already exists. For `409` or `422`, perform at most one bounded GET of the deterministic target path: if found, compare exact bytes (identical means already present; different means conflict); if absent, return a safe rejection corresponding to the original API failure. If the GET itself fails, return an unresolved result without another PUT.
- For timeout, connection loss, or a server-side error after the PUT may have reached GitHub, perform at most one bounded GET. An exact byte match verifies success; different bytes are a conflict; a missing/unreadable path remains outcome-unknown because a single read cannot prove that a delayed server-side commit will never appear. Never automatically retry the PUT.
- A create-only request must omit `sha`. Treat `201 Created` as the expected new-file success response and validate the returned path/content SHA/commit metadata before returning success. Treat unexpected `200 OK` as a protocol anomaly rather than silently accepting possible update semantics; verify the path once and fail closed if the result cannot be established.
- Update mocked tests to cover 201, unexpected 200, 404, 409, 422 with existing/missing path, 5xx, timeout-before-commit, timeout-after-commit, and GET failure. Assert at most one verification GET and never a second PUT.
- This is documentation-level contract analysis only. No real Contents API request or write was made.

Source: [GitHub REST API — Repository contents](https://docs.github.com/en/rest/repos/contents?apiVersion=2022-11-28)

## 15. Core service-context propagation finding (2026-12-28)

- Inspected Core 2026.12.4 `homeassistant/components/websocket_api/connection.py`: `ActiveConnection.context()` creates `Context(user_id=self.user.id)` with no parent ID for authenticated frontend commands.
- Inspected `homeassistant/components/websocket_api/commands.py`: the frontend script-run command obtains `connection.context(msg)` and passes that exact context to `Script.async_run`.
- Inspected `homeassistant/helpers/script.py`: service actions are invoked with `context=self._context`, preserving the script's incoming user context. Therefore a manually launched frontend script can invoke `github_reporter.upload_report` with the same admin `user_id` and `parent_id=None` as a direct frontend service call.
- This disproves the proposed `parent_id is None` guard as a way to distinguish direct service UI calls from frontend-started scripts. Do not implement or document it as UI-only protection.
- Recommended boundary: use `async_register_admin_service` and explicitly reject a missing `call.context.user_id`; the admin helper checks that user is known and administrator. Test non-admin and context-free rejection. Triggered automation/script calls should be tested on both supported Core versions; calls with no authenticated user context are rejected. A script/automation deliberately started by an administrator from the frontend may inherit the admin context and is therefore considered user-originated, not prohibited by a UI-only rule.
- This policy keeps the integration itself manual: it creates no schedules, listeners, automatic generation/upload chain, background tasks, or retries. It does not promise to prevent every user-authored automation from invoking the service.
- No Home Assistant runtime behavior was changed and no live HA test was performed.

## 16. Cross-version Core context confirmation (2026-12-28)

Source-level inspection was repeated against both supported Home Assistant Core tags, `2026.11.0` and `2026.12.4`.

- In both tags, `Context` contains `user_id`, `parent_id`, and `origin_event`.
- In both tags, `ActiveConnection.context()` returns `Context(user_id=self.user.id)` for authenticated frontend calls.
- In both tags, the WebSocket `handle_execute_script` command creates that connection context and passes it to `Script.async_run`.
- In both tags, script service actions call `hass.services.async_call(..., context=self._context)`, propagating the original context to child service calls.
- In both tags, `_async_admin_handler` checks the user only when `call.context.user_id` is truthy. With no user ID, it proceeds to run the service handler. The upload handler must independently reject a missing user ID.
- Therefore the supported authorization rule is: registered admin service plus explicit non-empty authenticated `user_id`; the admin wrapper validates that the user exists and is an administrator. Do not require `parent_id is None` as a direct-UI test. Admin-started scripts can inherit the same context.

### Required automated authorization tests

Run each test against both Core 2026.11.0 and 2026.12.4:

1. Authenticated administrator direct service call: accepted; handler invoked exactly once.
2. Authenticated non-administrator direct service call: rejected by admin wrapper; handler not invoked.
3. Missing `user_id` / context-free call: rejected by the upload handler; handler's protected operation not invoked.
4. Unknown user ID: rejected by admin wrapper; handler not invoked.
5. Frontend-started script using an administrator context: context propagation is preserved; behavior is allowed by the documented admin-authorized invocation contract. Do not call this UI-only.
6. Trigger-originated automation without an authenticated user context: rejected by the explicit missing-user guard. Test the actual service call path rather than inferring from `parent_id` or `origin_event`.
7. Frontend-started automation/script with administrator context: may inherit that context; document as an administrator-originated invocation rather than claiming all user-authored automation is blocked.

These source-level findings establish the relevant propagation and wrapper semantics; they do not replace the automated tests above. No HA runtime test or configuration change has been performed.

## 17. Mocked GitHub Contents API acceptance matrix

Before implementation, build deterministic mocked tests around the single create-only `PUT /repos/{owner}/{repo}/contents/{path}` request and, only where specified, one bounded `GET` verification. Never perform real writes in these tests.

| PUT result | Verification behavior | Expected result |
|---|---|---|
| 201 Created with matching path and commit metadata | No GET | Uploaded |
| 201 with malformed/mismatched response metadata | At most one GET if it can establish the exact target | Fail closed unless exact expected bytes are confirmed |
| 200 OK | One GET; never assume create-only success | Protocol anomaly unless exact intended bytes are independently confirmed |
| 409 or 422 | One GET | Exact bytes: already present; different bytes: conflict; absent: reject original failure; GET failure: unresolved |
| 5xx, timeout, or connection loss after PUT may have reached server | One GET | Exact bytes: verified present; different bytes: conflict; absent/unreadable: outcome unknown |
| 4xx other than documented conflict/validation cases | No blind retry; GET only if the response could follow a possibly committed write | Safe rejection |
| GET returns 404 after ambiguous PUT | No second PUT | Outcome unknown; user must decide whether to retry manually later |
| GET timeout/5xx | No second PUT | Outcome unknown |

Test assertions:
- Exactly one PUT maximum per service invocation.
- At most one verification GET, only for ambiguous/conflict outcomes.
- PUT never includes `sha`; no overwrite/update path.
- No automatic retry, including after timeout or ambiguous response.
- Verification compares exact serialized UTF-8 bytes, not just report ID or JSON semantic equivalence.
- All network requests use the fixed GitHub API host and bounded timeouts.
- Token, Authorization header, report body, and raw server response are absent from logs and user-facing errors.
- The selected config entry is resolved server-side; report input cannot select or override owner, repository, branch, path, token, or API host.
- Validation/serialization completes before the first network request.

This matrix is a test specification only. No GitHub API calls or writes were made.

## 18. Selected destination revalidation and configuration tests

The config-entry selector is a convenience control, not an authorization or integrity boundary. At invocation, resolve the supplied ID through Home Assistant's config-entry manager and fail closed unless the entry exists, belongs to `github_reporter`, and is in the expected usable state. Do not trust a selector's integration filter or the ID's appearance in the service form.

Revalidate the stored destination values before any network request:
- owner and repository are non-empty strings and pass the existing owner/repository validators;
- token is a non-empty string within the existing maximum length; never include it in errors/logs;
- branch passes `is_valid_branch`;
- report directory passes `is_valid_report_directory`;
- API base remains the fixed `https://api.github.com` constant;
- the selected entry's data/options are the sole source of destination settings.

Required mocked/config-entry tests:
1. Valid loaded `github_reporter` config entry: accepted and resolved to its own owner/repository/token/branch/report directory.
2. Unknown entry ID: rejected before network access.
3. Entry ID for another integration: rejected before network access.
4. Entry exists but is not in the usable loaded state: rejected safely before network access.
5. Malformed persisted owner, repository, token, branch, or report directory: rejected before network access.
6. Multiple configured destinations: only the selected entry's credentials and options are used; no fallback to another entry.
7. Report payload attempts to inject owner, repository, token, branch, path, API host, or permission scope: strict schema validation rejects it.
8. Two entries targeting the same repository: config flow's existing unique ID prevents duplicate setup; runtime must still use the selected entry rather than infer a destination from repository text.

These checks complement, rather than replace, the report schema validator and administrator authorization. No config flow, runtime, or live Home Assistant changes were made.

## 19. Upload response and input-size contract clarification (2026-12-28)

- Resolve the optional browser-URL question: the first upload response will not include a browser URL. The selected destination label, branch, repository-relative path, report ID, content SHA, and commit SHA when available are sufficient. This avoids introducing URL construction/encoding behavior and keeps the response allowlist small. A browser URL can be reconsidered only if a later user workflow demonstrates a need.
- Clarify the size boundary for the JSON-native object service input. Home Assistant has already parsed the service payload before the integration handler receives the dictionary, so the integration cannot truthfully promise to reject the raw request body before parsing. It must validate the parsed dictionary, deterministically serialize it, enforce the 262,144-byte UTF-8 ceiling, and complete all of those steps before any network request.
- The 256 KiB limit is therefore a canonical outbound-payload/network boundary, not a claim about Home Assistant's pre-parse request-body handling. Tests must assert that oversized canonical serialized payloads cause zero HTTP requests.
- These are design/documentation clarifications only; no service implementation, HA runtime change, or GitHub request was made.
