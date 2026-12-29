## Verified live upload milestone — 2026-12-29

The user approved and completed exactly one real upload from the installed Home Assistant integration. This is separate from the mocked-test evidence above.

- Generated report ID: `108cc0dd-5e00-4120-92c1-3100c979bab4`.
- Generated at: `2026-12-29T03:46:52Z`; HA Core `2026.12.3`; reporter `0.1.0`; schema v1.
- Source coverage: `core_metadata` = `collected`; omissions: none. No other diagnostic sources were collected.
- Destination: private repository `kraroed/home-assistant-reports`, branch `main`.
- Created path: `home-assistant-reports/v1/2026/12/29/108cc0dd-5e00-4120-92c1-3100c979bab4.json`.
- Content/blob SHA: `ffecfecadcb432561ad5202536309c80a4b7f32c`.
- Commit: [`80f64635bf5b990d808f58e31d6579cb74504b53`](https://github.com/kraroed/home-assistant-reports/commit/80f64635bf5b990d808f58e31d6579cb74504b53).
- File: [verified report](https://github.com/kraroed/home-assistant-reports/blob/main/home-assistant-reports/v1/2026/12/29/108cc0dd-5e00-4120-92c1-3100c979bab4.json).
- Independent verification fetched the exact path from GitHub, matched the returned blob SHA, checked the report contents against the generated report, and confirmed the commit metadata/diff. The successful create-only write also confirms the configured fine-grained token had the required Contents write access for this destination.

**Evidence boundary:** This confirms the live upload path and one actual publication, not broad Home Assistant diagnostic coverage. Schema v1 remains intentionally limited to Core metadata. The user's one-time upload approval is exhausted; do not perform another upload, test write, retry, or publication unless the user gives fresh explicit approval. Do not request or expose the token.

# Manual GitHub report upload

## Status

The explicit `github_reporter.upload_report` service is implemented on PR #7. It is separate from `github_reporter.generate_report`: upload accepts a supplied report and never invokes the report builder. The implementation is automated-test-only at this stage. No real GitHub report has been uploaded and no Home Assistant installation/configuration has been changed.

## Service contract

The service is registered while at least one `github_reporter` config entry is loaded and is removed after the final entry unloads.

Required inputs:

- `config_entry`: a Home Assistant config-entry selector filtered to `github_reporter`. The selected entry ID is resolved again by the handler; selector filtering is not treated as a security boundary.
- `report`: a JSON-native object. It must be a complete schema-v1 report returned by the local generation service and reviewed by the administrator before submission.

The service returns only fixed metadata: destination, branch, repository-relative path, report ID, content SHA, and commit SHA when the GitHub response provides one. It does not return the report body, token, authorization header, or a browser URL.

## Authorization and destination

The service uses Home Assistant's administrator-service helper and independently rejects calls with no authenticated `user_id`. The helper validates a supplied user ID as an administrator. This is an authenticated-administrator boundary, not a direct-service-UI-only boundary: an administrator-started script can propagate the same user context. The integration itself creates no schedules, listeners, background upload tasks, or automatic generate-and-upload chain.

At invocation, the selected entry must exist, belong to `github_reporter`, and be in the loaded state. The handler revalidates owner, repository, token length/non-emptiness, branch, and report directory before any HTTP request. Only the selected entry supplies destination settings; the report cannot override credentials, repository, branch, path, API host, or permission scope.

## Create-only transport

The service validates and deterministically serializes the supplied object using the shared schema-v1 validator before making a request. The canonical UTF-8 payload is limited to 262,144 bytes. This limit applies after Home Assistant has parsed the JSON-native service input.

The destination path is deterministic:

`<report_directory>/v1/YYYY/MM/DD/<report_id>.json`

The date is derived from the report's UTC `generated_at` value. The only write is a single GitHub Contents API PUT with no `sha` field. The API host is fixed to `https://api.github.com`; requests use Home Assistant's shared aiohttp session and a bounded timeout.

- Expected `201 Created`: validate the returned path, content SHA, and commit SHA.
- Unexpected `200`, `409`, `422`, malformed or unreadable `201` success metadata, timeout/connection loss, or server error: make at most one bounded GET to verify the exact target path. HTTP redirects are disabled for both requests.
- Verification compares exact decoded UTF-8 bytes, not parsed JSON equivalence.
- Identical bytes mean already present/verified; different bytes mean conflict.
- A missing path after `409`/`422` is a safe rejection. A missing path after a potentially committed timeout/server error remains outcome-unknown.
- Verification failure or outcome-unknown never triggers another PUT. The administrator must decide whether to retry manually later.

Other definitive 4xx responses are rejected without retry. The implementation does not probe token write permissions, create test files, overwrite files, persist report history, or upload automatically. Fine-grained tokens must be restricted to the selected private repository with Contents: write; the actual scope is first exercised only by a separately approved real upload.

## Privacy and error handling

The report schema remains Core metadata only. Errors are generic and do not include tokens, request headers, report contents, or raw GitHub response bodies. No report is written to the Home Assistant filesystem or retained by this integration.

## Automated coverage and remaining validation

Mocked tests cover create-only success, exact-byte idempotency, different-byte conflict, unexpected 200, timeout-after-commit, server-error with missing target, 422 with missing target, verification failure, invalid report rejection before network, malformed persisted owner/repository/token/branch/report-directory settings, unloaded and wrong-integration destinations, missing authenticated user context, authenticated administrator success, and non-admin rejection. Service registration/unregistration is also tested.

The supported CI matrix remains HA Core 2026.11.0 and 2026.12.4. Exact-head CI passed on implementation head `5866c6d36f314c10c4ef19e9d1b32e392c0848e4`, run `52402635771`: Home Assistant validation and both Python test legs passed; HACS was skipped because the repository is private. A later documentation-inclusive head `e4677b38b860294365ab2b96f84679c3f11f7884`, run `52402924667`, also passed all required checks (HA validation and both Python legs); HACS was skipped because the repository is private. The subsequent transport-hardening head `4b7b578912354f642f93b9a5c3fe41ca335fcabd` failed exact-head run `52403437030` on both Core test legs: 112 tests passed and the malformed-201 regression test failed during fixture construction because its mock omitted the required HTTP status argument. Home Assistant validation passed; HACS was skipped because the repository is private. This was a test-fixture error; the transport implementation itself was not shown to fail. The fixture now supplies status `201`; this correction requires a fresh exact-head CI run. The mocked suite also exercises authenticated administrator success, non-admin rejection, missing user context, and malformed owner/repository/token/branch/report-directory settings.

After exact-head CI passes for the corrected regression fixture, the next separate validation is a user-side Home Assistant mobile service-editor check: distinguish multiple configured destinations and paste a complete schema-v1 JSON object into the object selector. Live HA installation/invocation and any real GitHub write require separate explicit approval. PRs #1–#7 remain open, draft, and unmerged.
