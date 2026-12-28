# Architecture

**Status:** proposed architecture with the first integration foundation implemented on `feature/integration-foundation`. Report collection and upload do not exist yet.

## Implemented foundation\n\n- `custom_components/github_reporter/manifest.json` declares the `github_reporter` config-flow integration.\n- `config_flow.py` accepts a GitHub owner, private repository, and fine-grained token. The token field is password-masked.\n- `github.py` uses Home Assistant's shared aiohttp session to read repository metadata from the fixed GitHub.com API host. It requires the repository's `private` field and `permissions.push` to be true. That `permissions.push` value describes the authenticated account's repository access; it does not prove the fine-grained token's Contents: write scope. The first real upload must verify that scope.\n- The setup check is read-only; it does not create a test file, call the Contents write API, or collect Home Assistant data. GitHub does not provide a read-only endpoint that proves the token's Contents: write grant.\n- `options` stores only a branch and validated relative report directory.\n- `async_setup_entry` intentionally performs no network request.\n- The initial tests and CI workflow are authored; exact-head results remain pending.\n\n## Component boundaries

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
   - Collect -> normalize -> validate -> redact -> apply limits -> serialize JSON/Markdown -> calculate content hash.
   - Never send raw provider objects directly to GitHub.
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

## Data flow

1. User configures a destination and credential.
2. User explicitly enables one or more report sources for that destination.
3. An explicit manual action requests a report in the first release.
4. Providers collect only enabled sources.
5. Common pipeline validates schema, redacts, caps payload, and records omissions/coverage.
6. User-selected repository receives only the final serialized report.
7. Delivery outcome is recorded locally without storing credential material.
8. User can inspect report status and upload history.

## Isolation and lifecycle

- No network call during module import, integration setup, or HA startup except a minimal connection check explicitly requested by the user.
- No diagnostic report upload on setup, startup, or config entry creation.
- Background jobs must be cancellable on unload and must not outlive config-entry lifecycle.
- Use HA-supported async APIs; never block the event loop with synchronous network or file operations.
- Bound concurrency per destination and avoid parallel writes to the same path.
- Separate collection failures from upload failures in the result model.
- Keep failed uploads retryable without recollecting sensitive data unnecessarily; define whether a sanitized payload may be retained locally and cap its retention before implementation.

## Report contract (proposed)

A versioned envelope should contain:
- schema identifier and version;
- report ID and generated timestamp;
- Home Assistant Core version and reporter integration version;
- source coverage (collected, unavailable, disabled, failed);
- bounded source sections with source-specific versions;
- omission/truncation counts and reasons;
- redaction summary that does not reveal removed secret values.

Avoid user names, addresses, precise location, credentials, raw config, arbitrary entity IDs, and raw attribute values by default. Any future exception requires an explicit source-specific privacy review and user-facing explanation.

## GitHub write model

- Use GitHub REST Contents API create/update for a dedicated report file path.
- The first implementation uses a fine-grained personal access token scoped to the single selected repository and Contents: write. Do not request workflow, administration, issues, pull requests, or other write permissions.
- The destination owner/repository is entered by the user; do not require repository enumeration or broad account access.
- Validate repository identity, branch, normalized relative report path, file size, and expected API response.
- For updates, retrieve the current file SHA and serialize writes to that path; handle conflicts without force-overwriting.
- Never write under `.github/workflows`, application source paths, or any path outside the dedicated report directory.
- GitHub App authentication may be reconsidered if multi-user distribution or token lifecycle makes it materially better.

## Decisions still required

- Exact supported HA/Core/Python versions (not yet declared).
- Whether the first report is JSON-only or paired with Markdown.
- Exact first-party Home Assistant data providers and stable public APIs.
- Whether private-only destinations are mandatory for the first release or public destinations can be supported safely with a strong disclosure gate.
- First report path/rotation model and local upload-history retention.
- Schedule model and event sources for later phases.
