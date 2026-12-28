# Manual local report generation

> **Superseding status — 2026-12-28:** The local-only report-generation service is implemented on draft PR #6 and exact-head CI passed in run `52391237345` on head `7b7179926204229faef159b19e79122967228c1f`: HA 2026.11.0 tests, HA 2026.12.4 tests, and Home Assistant validation passed. HACS was skipped because the repository is private. Older pending/queued CI references later in this document are historical. This does not claim live installation or invocation in the user's HA instance; that still requires explicit approval. GitHub upload remains a separate future design.

**Status:** the local-only service is implemented in draft PR #6; exact-head CI and review are pending. This document records its normative contract. It does not authorize a live Home Assistant installation, a report upload, or an automatic collection path.

## Goal

Allow a Home Assistant administrator to explicitly request a minimal schema-v1 report and inspect the result locally before any delivery feature exists.

The first version contains only the already-approved `core_metadata` source: Home Assistant Core version and this integration's version. It must not read entities, devices, areas, labels, states, services, integrations inventory, configuration, logs, recorder data, or any other Home Assistant information.

## Implemented interaction

- Register one integration action named `github_reporter.generate_report` with `SupportsResponse.ONLY` and an empty schema that rejects extra fields.
- Register it as an administrator-only action using Home Assistant's `async_register_admin_service` helper. The handler returns a JSON-serializable dictionary containing the report document; failures are raised as safe Home Assistant service exceptions.
- Declare the action in `services.yaml` so it is discoverable in the Home Assistant UI.
- The action accepts no user-supplied data fields in v1. In particular, it accepts no destination, path, source list, template, free text, or arbitrary options.
- The service is explicitly invoked by an administrator from Home Assistant's service/action interface or a user-created dashboard/script action.
- Each invocation constructs one fresh report through `async_build_core_metadata_report(hass)`, validates it with the shared schema-v1 validator, and returns the report as a service response.
- The caller receives the structured JSON document in the response. No file is written, no report is retained after the response, and no GitHub request is made.
- A repeated invocation creates a new UUIDv4 and timestamp. The report content remains limited to the schema-v1 allowlist.

Current Home Assistant developer guidance documents response-capable actions through `SupportsResponse.ONLY`; action responses are JSON-serializable dictionaries and errors are raised as exceptions. The developer guidance also provides `async_register_admin_service` for administrator-only actions. The declared minimum is Home Assistant Core 2026.11.0. The exact API imports/signatures were checked against Core 2026.11.0 and 2026.12.4 before implementation. Both versions provide these APIs; the corrected exact-head test matrix for the preceding report-builder PR passed on both versions.

## Hard safety boundaries

1. **Explicit invocation only.** No report construction during import, setup, config-entry creation, startup, restart, reload, options changes, or unload.
2. **No automatic triggers.** No schedule, event listener, polling, retry loop, or background task.
3. **No network.** The generation path must not call GitHub, resolve destinations, or make any outbound request.
4. **No writes or persistence.** Do not create files, update entities, write helpers, or retain the generated document in config-entry data, options, coordinator state, or persistent storage.
5. **No credentials.** The report builder must not read the GitHub token or destination settings. The service must not accept a repository, branch, path, or credential argument.
6. **Fixed source.** Only `core_metadata` is enabled. No user-selectable sources until each source has an approved privacy contract and schema support.
7. **Strict output.** Use the existing validator and deterministic serializer. Never serialize arbitrary Home Assistant objects or mappings.
8. **Bounded result.** Preserve the existing 256 KiB final UTF-8 payload limit. Current Core metadata output should be substantially smaller.
9. **Failure isolation.** If version metadata cannot be resolved or validation fails, return a safe service error. Do not return partial or unvalidated content, and do not log report contents or credentials.
10. **Lifecycle safety.** Register the service once with the integration lifecycle and remove it on unload. Do not leave a service callable after the integration is unloaded.

## Implementation boundaries

- Keep `report_builder.py`, `metadata.py`, `report.py` as the only report-construction/validation path.
- Add a narrow service module (or equivalent small registration function) that delegates to the metadata adapter and serializer; it must not duplicate schema construction.
- Register/unregister through the integration's normal setup/unload lifecycle only after the service is implemented and reviewed. Since multiple config entries share one domain-level action, use one domain-wide registration with explicit loaded-entry lifecycle tracking (or an equally safe singleton mechanism); do not register duplicate handlers. Remove the action when the final active config entry unloads. Service registration itself must perform no collection.
- Declare and test the minimum HA version/API contract before relying on service response support.
- Keep all GitHub transport modules out of the service dependency path.
- Do not add entities, sensors, diagnostics exports, local history, or dashboard resources in this slice.

## Acceptance tests

### Unit tests
- Service handler calls the metadata adapter only when invoked.
- The handler returns a valid schema-v1 report with exactly the approved fields.
- A second invocation returns a distinct valid UUIDv4.
- Metadata-loader errors and validator/serializer errors become safe service failures.
- No token, owner, repository, branch, report directory, or config-entry data is accessed.
- No arbitrary service input is accepted or copied into output.
- Serialized response respects the 256 KiB cap.

### Lifecycle tests
- Importing the integration does not generate a report.
- Setting up an entry registers the service but does not invoke the metadata adapter.
- Startup/setup makes no new network request.
- Unloading removes the service.
- A call after unload cannot generate a report.

### Integration and CI
- Run focused service tests and the complete Python suite.
- Run Home Assistant validation/hassfest.
- Test against the declared minimum supported HA version and the current supported HA version.
- Record exact-head CI for the final implementation commit.
- Live installation and service invocation in the user's HA instance remain a separate approval gate.

## Explicitly out of scope

- GitHub upload or any other network delivery.
- Local files, download links, report history, retention, or caching.
- Markdown summaries.
- Additional Home Assistant sources.
- Scheduling, event triggers, retries, or background work.
- UI/dashboard cards, entities, notifications, or automatic status sensors.
- Public GitHub repositories.

## Resolved compatibility decision and remaining implementation gates

**Proposed minimum supported runtime:** Home Assistant Core 2026.11.0 and Python 3.14.2 or newer. The upstream Core tag `2026.11.0` was inspected directly: it contains `homeassistant.core.SupportsResponse.ONLY` and `homeassistant.helpers.service.async_register_admin_service`; its `pyproject.toml` declares `requires-python = ">=3.14.2"`.

The test suite has migrated to Home Assistant's official version-matched `pytest-homeassistant` package. Exact-head run `52388503976` on PR #5 head `8af0c855e35428ef0578d2bb679b35e7477b612d` passed both Core/package versions 2026.11.0 (minimum) and 2026.12.4 (current as of 2026-12-28), plus Home Assistant validation. CI uses Python selector `3.14`, allowing setup-python to select an available patch release satisfying Core's >=3.14.2 requirement. It explicitly pins `habluetooth` to the corresponding Core Bluetooth manifest version (7.1.2 and 7.2.1). HACS was skipped because the repository is private.

The official package migration replaces `pytest-homeassistant-custom-component`, changes imports to `pytest_homeassistant`, and removes the obsolete Bluetooth fixture override. The `hass` fixture enables custom integrations by default, so redundant `enable_custom_integrations` fixture parameters are removed.

### Remaining validation gates
1. Pass the focused service tests and full suite on Core 2026.11.0 and 2026.12.4.
2. Pass Home Assistant validation/hassfest and reconcile exact-head CI evidence.
3. Keep live installation and invocation in the user's HA instance behind a separate explicit approval gate.

The service should be registered once while at least one config entry is loaded and removed when the final active config entry unloads. Additional entries must not register duplicate handlers. Registration must not call the metadata adapter or generate a report. The handler delegates to the existing metadata adapter, factory, validator, and serializer; it must not duplicate schema construction.

`async_register_admin_service` checks administrator access for callers with a user context. Context-free system/automation calls follow the helper's own semantics; tests and documentation must not claim that every context-free call is rejected.

The service implementation is present only on open draft PR #6. CI run `52390079083` passed Home Assistant validation but exposed a lifecycle test-order issue on both Python matrix legs. The test now sets up the first entry before adding the second. Corrected exact-head run `52390928103` is queued on head `e7a51b557f38651d64446b131d028bb13f513b9a`; do not claim CI validation until both matrix legs and Home Assistant validation pass. No live HA installation, report persistence, or upload is authorized.

## Home Assistant developer references
- [Actions in integrations — response data and `SupportsResponse`](https://developers.home-assistant.io/docs/core/integration/actions/)
- [Action registry — administrator-only registration and lifecycle](https://developers.home-assistant.io/docs/core/integration/actions/)
- [Actions in automations and scripts — inspecting action response data](https://www.home-assistant.io/docs/automation/action/)