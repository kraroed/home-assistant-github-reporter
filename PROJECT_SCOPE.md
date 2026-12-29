# Project scope

## Mission
Provide a standalone Home Assistant custom integration that securely publishes selected, bounded, privacy-reviewed Home Assistant diagnostic and operational reports to GitHub repositories configured by the user.

The product is Home Assistant-specific. It is not a generic data-export platform and does not report unrelated software projects.

## Repository
- GitHub: https://github.com/kraroed/home-assistant-github-reporter
- Integration domain (planned): `github_reporter`
- HACS distribution: Home Assistant integration repository (planned).

## Core principles
1. **Opt-in:** reporting and outbound GitHub access are disabled until explicitly configured and enabled.
2. **Least data:** explicit source/field allowlists, bounded records, versioned schemas, and no unrestricted HA dumps.
3. **Least privilege:** credentials scoped to selected repositories and minimum required GitHub permissions.
4. **Local control:** users choose destination, branch/path, report profile, schedule, and included sources.
5. **Failure isolation:** GitHub/API failures never block HA startup or normal operation.
6. **Transparency:** show what is collected, what is omitted, redaction limitations, destination, and upload outcome.
7. **Read-only:** no repair or control actions against Home Assistant.
8. **Home Assistant-only:** multiple destinations/profiles organize Home Assistant information only.

## In scope
- Home Assistant Core, Supervisor, and OS version/status metadata when available through supported HA interfaces.
- Installed integration/config-entry lifecycle summaries using supported registries/APIs, without exporting config-entry data/options or credentials.
- Bounded entity availability summaries and explicitly selected entity metadata; no unrestricted attributes or full state dumps.
- Automation/script status and selected execution/error summaries only where supported by stable, privacy-reviewed APIs.
- Device/service summaries and backup/recorder health signals only after their supported data source and privacy boundary are documented.
- Home Assistant startup, shutdown, restart, integration setup, and recovery events where event semantics are stable and collection is bounded.
- Explicit opt-in diagnostic adapters for compatible Home Assistant custom integrations. Health Manager is a candidate first adapter, not a dependency.
- Multiple GitHub destinations and Home Assistant-specific report profiles.
- JSON report schema, Markdown summaries, scheduled/manual/event-triggered reporting, change detection, retry/backoff, upload history, and verification.
- Optional native HA entities/services and a Lovelace companion only after the core reporting engine is stable.

## Out of scope
- RustGIS and all other non-Home-Assistant project reporting.
- Generic CI/build/test reporting for external software repositories.
- Cloud analytics, telemetry to a vendor service, or a hosted processing backend.
- Uploading full HA configuration, secrets, arbitrary files, unrestricted entity attributes, full Recorder history/database, or raw log archives.
- Automatic repairs, configuration changes, entity/device control, restart/update actions, or arbitrary GitHub write operations.
- Creating GitHub issues, pull requests, source commits, releases, or modifying application code.
- Treating a successful GitHub upload as proof that a reported condition is healthy or resolved.

## Security and privacy baseline
- Default disabled; no outbound request before explicit setup/enablement.
- Private repository recommended. A public destination requires a clear, explicit acknowledgement and warning.
- Fine-grained credential limited to selected repositories and report-content write access; no administration, workflow, issue, PR, or code-management permissions.
- Credentials stored through Home Assistant config-entry/options mechanisms where appropriate; never persisted in report data or logs.
- Validate destination owner/repository/branch/path and reject unsafe paths or unexpected API hosts.
- Redact before JSON/Markdown rendering and before upload; cap output size and record counts.
- Reports identify source coverage and omissions; redaction is not a guarantee of anonymity.

## Definition of done
A capability is complete only when its behavior and privacy boundary are documented, automated tests cover success/failure/malformed/oversize cases, relevant CI passes on the exact commit, HACS/hassfest validation passes where applicable, and any required live HA test is recorded. Installation and user-confirmed runtime behavior are separate gates. Merge and release require explicit user approval.
