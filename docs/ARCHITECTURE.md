# Architecture

> **Superseding implementation status — 2026-12-28:** PR #6 implements the explicit local-only `github_reporter.generate_report` service. Exact-head run `52391237345` on `7b7179926204229faef159b19e79122967228c1f` passed Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4); HACS was skipped because the repository is private. Older statements below describing the service as proposed/not implemented or PR #6 CI as pending are historical and superseded. No GitHub upload client/action exists. The next phase is a separate upload design review; implementation and any upload remain separate approval gates.

**Status:** integration foundation, strict report schema v1 validator/serializer, and typed Core metadata factory/adapter are implemented on stacked draft branches. PR #5 exact-head run `52388503976` passed both official Python test matrix legs (Core 2026.11.0 and 2026.12.4) and Home Assistant validation; HACS was skipped because the repository is private. No user-facing report-generation service or upload path is implemented.

## Implemented foundation

- `custom_components/github_reporter/manifest.json` declares the `github_reporter` config-flow integration.
- `config_flow.py` accepts a GitHub owner, private repository, and fine-grained token. The token field is password-masked.
- `github.py` uses Home Assistant's shared aiohttp session to read repository metadata from the fixed GitHub.com API host. It requires the repository's `private` field and `permissions.push` to be true. That `permissions.push` value describes the authenticated account's repository access; it does not prove the fine-grained token's Contents: write scope. The first real upload must verify that scope.
- The setup check is read-only; it does not create a test file, call the Contents write API, or collect Home Assistant data. GitHub does not provide a read-only endpoint that proves the token's Contents: write grant.
- `options` stores only a branch and validated relative report directory.
- `async_setup_entry` intentionally performs no network request.
- PR #2 exact head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` passed Python tests and Home Assistant validation in CI run `52381703725`; HACS validation was skipped because the repository is private.

## Component boundaries

1. **Config flow / destination registry**
   - One Home Assistant config entry represents one GitHub repository destination in the first implementation.
   - Config flow collects the required repository identity and credential, then validates private-repository visibility and push access without uploading diagnostic data.
   - Optional source selection, branch/path, report format, and schedule belong in options, not credential fields.
   - Destination creation never implicitly enables or uploads reports.
2. **Credential provider**
   - Supplies a fine-grained GitHub personal access token only to the GitHub API client at request time.
   - Credentials belong in config-entry `data`; optional reporting preferences belong in `options`.
   - Support reauthentication when credentials expire or are revoked.
   - Never expose token values to entities, diagnostics, logs, report providers, or templates.
3. **Profile manager**
   - A destination config entry owns one Home Assistant-specific report profile: selected sources, schedule, output formats, limits, and privacy options.
   - Multiple config entries provide multiple destinations; each destination is independently enabled/disabled.
   - Profiles cannot report unrelated software-project information.
4. **Source providers**
   - Collect bounded, documented data through supported Home Assistant APIs.
   - Each provider declares schema/version, fields, limits, omissions, and privacy classification.
   - Optional custom-integration adapters are opt-in and cannot bypass the common validation/redaction pipeline.
5. **Report pipeline**
   - Collect -> construct typed allowlisted model -> validate -> redact where a future reviewed source needs it -> apply limits -> serialize JSON -> calculate content hash.
   - Never send raw provider objects or arbitrary dictionaries directly to GitHub.
6. **GitHub transport**
   - GitHub.com HTTPS REST API client with strict host/path validation, bounded timeouts, rate-limit handling, and least-privilege writes.
   - Use the repository Contents API to create/update only files inside a dedicated report directory.
   - Do not use arbitrary API hosts or report-controlled destinations.
7. **Delivery manager**
   - Handles explicit manual uploads first; scheduled/event-triggered uploads are later phases.
   - Uses per-destination serialization, retry/backoff, duplicate suppression, and bounded local history.
   - GitHub failures are contained and cannot block HA startup or coordinator updates.
8. **HA interface**
   - Exposes clear destination/report status and explicit user-triggered actions.
   - No arbitrary shell, file browsing, or service execution.

## Home Assistant configuration model

- Use a config flow for destination identity and required credential.
- Store the token in config-entry `data`, not `options`; options are for non-secret preferences such as selected sources, report path, branch, schedule, and format.
- Use a reauthentication flow for revoked/expired credentials.
- Use an options flow with reload when options change and runtime components need reconstruction.
- One config entry per repository destination is the first-release model. This keeps repository/token scope explicit and avoids requiring repeatable config subentries in the initial implementation.
- The config flow must not upload diagnostic content. It may make a minimal authenticated API request to validate repository access and permissions.
- Follow current Home Assistant config-entry lifecycle rules and ensure unload cancels listeners/jobs and closes resources.

## Version 1 report contract

The normative contract is `docs/REPORT_SCHEMA.md`; the machine-readable JSON Schema is `docs/schemas/report-v1.schema.json`.

The first version is intentionally JSON-only and metadata-only:
- Fixed schema identifier and integer schema version.
- Random UUIDv4 report identifier; it is not derived from a user, installation, device, or repository.
- UTC generation timestamp.
- Home Assistant Core version and reporter integration version.
- Bounded source-coverage records using fixed source IDs and controlled status values.
- Bounded omission counters using controlled reason codes.
- No free-text fields, extension maps, or arbitrary attributes.

Schema v1 permits only the `core_metadata` source. Additional providers require a reviewed schema change or a new schema version; they cannot introduce new source IDs or data fields silently. Every object rejects unknown properties. The final UTF-8 JSON payload is capped at 256 KiB. The runtime validator and deterministic serializer are implemented in `custom_components/github_reporter/report.py` on PR #4. They remain isolated from Home Assistant startup and GitHub transport; no collector or uploader exists.

## Data flow

1. User configures a destination and credential.
2. User explicitly enables one or more report sources.
3. An explicit manual action requests a report in the first release.
4. Providers collect only enabled sources and return bounded typed values.
5. The report model is constructed from the allowlist; validation rejects unknown or invalid data.
6. Any future text-bearing source passes a separately reviewed redaction stage before serialization.
7. The serializer emits deterministic UTF-8 JSON and enforces the final byte cap.
8. User-selected repository receives only the validated final serialized report.
9. Delivery outcome is recorded locally without storing credential material.
10. User can inspect report status and upload history.

## Isolation and lifecycle

- No network call during module import, integration setup, or HA startup except a minimal connection check explicitly requested by the user.
- No diagnostic report upload on setup, startup, or config entry creation.
- Background jobs must be cancellable on unload and must not outlive config-entry lifecycle.
- Use HA-supported async APIs; never block the event loop with synchronous network or file operations.
- Bound concurrency per destination and avoid parallel writes to the same path.
- Separate collection failures from upload failures in the result model.
- Keep failed uploads retryable without recollecting sensitive data unnecessarily; define whether a sanitized payload may be retained locally and cap its retention before implementation.

## Explicit local report generation (proposed; not implemented)\n\nThe proposed first user-facing reporting action is documented in [MANUAL_REPORT_GENERATION.md](MANUAL_REPORT_GENERATION.md). It is an administrator-invoked Home Assistant service that returns one validated schema-v1 Core metadata document as a service response. It must not persist the report, read destination credentials, make network requests, or run during setup/startup. Implementation is blocked on declaring the minimum supported Home Assistant version and verifying the service-response and authorization APIs on that version. The service-response design must be revised before implementation if those APIs are not supported.\n\n## GitHub write model

- Use GitHub REST Contents API create/update for a dedicated report file path.
- The first implementation uses a fine-grained personal access token scoped to the single selected repository and Contents: write. Do not request workflow, administration, issues, pull requests, or other write permissions.
- The destination owner/repository is entered by the user; do not require repository enumeration or broad account access.
- Validate repository identity, branch, normalized relative report path, file size, and expected API response.
- For updates, retrieve the current file SHA and serialize writes to that path; handle conflicts without force-overwriting.
- Never write under `.github/workflows`, application source paths, or any path outside the dedicated report directory.
- GitHub App authentication may be reconsidered if multi-user distribution or token lifecycle makes it materially better.

## Decisions still required

- Exact supported HA/Core/Python versions (not yet declared).
- Exact first-party Home Assistant data providers beyond Core metadata.
- Whether private-only destinations are mandatory for the first release or public destinations can be supported safely with a strong disclosure gate.
- First report path/rotation model and local upload-history retention.
- Schedule model and event sources for later phases.


## Implemented report v1 validation layer

The pure module `custom_components/github_reporter/report.py` now implements:
- Exact-key validation for the root, nested version objects, coverage records, and omission records.
- Fixed schema identifier/version, UUIDv4 report ID, UTC timestamp shape and calendar validation.
- Version string limits, source/status/reason allowlists, unique source IDs, unique omission pairs, and strict bounded integer counts.
- JSON parsing with duplicate object-key rejection.
- Deterministic compact UTF-8 serialization with stable key ordering and non-finite values disabled.
- Final encoded payload-size enforcement.

The module is deliberately isolated: it does not access Home Assistant objects, config entries, network clients, or GitHub. Integration setup does not call it. It is not a collector, report factory, service, or uploader. Automated tests are in `tests/test_report.py`; exact-head CI evidence is recorded in `CURRENT_STATUS.md` after completion.


## Typed Core metadata report construction

PR #5 adds `custom_components/github_reporter/report_builder.py`, a pure factory that accepts only two explicit scalar version strings: Home Assistant Core version and reporter integration version. It constructs the exact schema-v1 document, creates a fresh UUIDv4, timestamps in UTC, and calls the shared validator before returning the report. Deterministic timestamp/UUID injection is available for tests.

The factory does not inspect Home Assistant objects or config entries and is not called by `async_setup_entry`. The narrow caller is implemented in `custom_components/github_reporter/metadata.py`; it reads only the Core version constant and loader-backed integration manifest version, then passes those two scalar strings to the factory. It does not pass arbitrary metadata dictionaries. No collection, service, scheduler, GitHub client, or upload path is connected.


## Home Assistant Core metadata runtime adapter

PR #5 also adds `custom_components/github_reporter/metadata.py`. Its async adapter obtains the Core version from `homeassistant.const.__version__` and the reporter integration version from Home Assistant's loader via `async_get_integration(hass, DOMAIN)` and `Integration.version`. It passes only those two scalar strings into the pure schema-v1 factory. A missing/non-string manifest version is rejected, and loader failures propagate to the caller.

The adapter is not invoked by `async_setup_entry` or startup. It does not read config entries, collect other HA data, schedule work, make network requests, or upload. Automated tests mock the loader boundary and verify the exact allowlist. This is not yet live-runtime confirmation on the user's HA installation.


## PR #5 exact-head validation and current boundary
The typed factory and runtime metadata adapter are implemented and tested. Exact-head run `52385808696` for `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` passed Python tests and Home Assistant validation; HACS was skipped because this repository is private. The adapter remains deliberately disconnected from `async_setup_entry`, startup, config-entry reads, scheduling, general collection, GitHub transport, and upload. The next component should be an explicitly invoked local report-generation action, designed independently from any later GitHub upload action.


## Supported runtime and test harness decision

The supported minimum is Home Assistant Core 2026.11.0 with Python 3.14.2 or newer; the second tested version is Core 2026.12.4. Direct inspection of upstream tag `2026.11.0` confirmed `homeassistant.core.SupportsResponse.ONLY`, `homeassistant.helpers.service.async_register_admin_service`, and `requires-python = ">=3.14.2"` in Core's `pyproject.toml`. Exact-head run `52388503976` on PR #5 head `8af0c855e35428ef0578d2bb679b35e7477b612d` passed both official version-matched `pytest-homeassistant` test legs and Home Assistant validation. CI uses Python selector `3.14` and matches `habluetooth` to each Core manifest pin: 7.1.2 for 2026.11.0 and 7.2.1 for 2026.12.4. HACS was skipped because the repository is private.

The official package replaces the legacy community package, provides the `pytest_homeassistant` import namespace, enables custom integrations through the `hass` fixture by default, and does not need the obsolete Bluetooth fixture override. Do not install it alongside `pytest-homeassistant-custom-component`.
