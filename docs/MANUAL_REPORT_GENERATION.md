# Manual local report generation — design

**Status:** proposed design; not implemented. This document specifies the next isolated vertical slice after the typed Core metadata builder. It does not authorize a live Home Assistant installation, a report upload, or an automatic collection path.

## Goal

Allow a Home Assistant administrator to explicitly request a minimal schema-v1 report and inspect the result locally before any delivery feature exists.

The first version contains only the already-approved `core_metadata` source: Home Assistant Core version and this integration's version. It must not read entities, devices, areas, labels, states, services, integrations inventory, configuration, logs, recorder data, or any other Home Assistant information.

## Proposed interaction

- Register one integration service named `github_reporter.generate_report`.
- The service accepts no user-supplied data fields in v1. In particular, it accepts no destination, path, source list, template, free text, or arbitrary options.
- The service is explicitly invoked by an administrator from Home Assistant's service/action interface or a user-created dashboard/script action.
- Each invocation constructs one fresh report through `async_build_core_metadata_report(hass)`, validates it with the shared schema-v1 validator, and returns the report as a service response.
- The caller receives the structured JSON document in the response. No file is written, no report is retained after the response, and no GitHub request is made.
- A repeated invocation creates a new UUIDv4 and timestamp. The report content remains limited to the schema-v1 allowlist.

This service-response design is conditional on the declared minimum supported Home Assistant version providing the required service response API. The project has not yet declared its minimum supported HA version. If the eventual supported-version decision makes service responses unavailable or inconsistent, stop and revise this design before implementation; do not silently substitute persistent storage or an upload.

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
- Register/unregister through the integration's normal setup/unload lifecycle only after the service is implemented and reviewed. Service registration itself must perform no collection.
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

## Decisions still open before implementation

1. Declare minimum supported Home Assistant Core and Python versions.
2. Verify the service-response API contract and the expected user-facing way to inspect/copy its response on those versions.
3. Decide the exact service registration location and error surface from current Home Assistant developer guidance.
4. Confirm that the service can be invoked only by an authorized administrator using supported Home Assistant service permissions.

No implementation should begin until these points are resolved and the design is reviewed.