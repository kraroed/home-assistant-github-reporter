# Home Assistant GitHub Reporter

A standalone Home Assistant custom integration for publishing **selected, privacy-reviewed Home Assistant diagnostic and operational reports** to GitHub repositories you control.

The reporter is Home Assistant-specific. It is not a general-purpose reporting framework and does not report unrelated software projects.

> **Early project status:** repository and documentation foundation only. No integration code, GitHub authentication flow, report collector, scheduler, or live Home Assistant validation has been implemented yet.

## Project goals

- Collect bounded, explicitly selected Home Assistant diagnostic information.
- Publish JSON reports and human-readable Markdown summaries to one or more configured GitHub repositories.
- Support scheduled, manual, and carefully scoped event-triggered reports.
- Keep reporting optional: a GitHub outage must never impair Home Assistant operation.
- Make data selection, redaction, destination, retention, and upload behavior understandable and reviewable.
- Support Home Assistant itself and compatible Home Assistant integrations through explicit, documented data providers.

## Privacy and safety defaults

- No GitHub connection or outbound reporting until the user configures and enables a destination.
- No unrestricted Home Assistant state dump, full configuration export, secrets file, credential, raw log archive, or arbitrary entity-attribute upload.
- Collect only documented fields from approved Home Assistant data sources; use bounded limits and explicit allowlists.
- Redact before serialization and upload. Redaction is defense in depth, not a guarantee of anonymity; reports must remain reviewable.
- Prefer private repositories. Public destinations must require an explicit acknowledgement in the UI and documentation.
- Use a narrowly scoped GitHub token with access only to selected repositories and only the permissions required to write report contents.
- Never log or include credentials in reports, exceptions, diagnostics, or support bundles.
- No automatic repairs, configuration changes, entity/device control, restarts, issue creation, pull requests, code commits, or releases.
- Upload failures must be isolated from Home Assistant startup and normal operation.

See [PROJECT_SCOPE.md](PROJECT_SCOPE.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md), and [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Planned capabilities

1. **Destination management:** multiple repository destinations, branch/path configuration, token handling, and connection validation.
2. **Report profiles:** Home Assistant-specific source selection, output format, schedule, and privacy policy per destination.
3. **Report engine:** versioned JSON schema, Markdown summary, deterministic filenames, bounded payloads, and duplicate/change detection.
4. **Delivery:** manual upload, scheduled upload, retry/backoff, upload verification, and local delivery history.
5. **Home Assistant sources:** Core/platform metadata and carefully bounded integration, entity, automation, device, backup, and recorder signals where supported by stable public APIs.
6. **Integration adapters:** explicit opt-in providers for compatible Home Assistant custom integrations. The Health Manager is a candidate first adapter, not a dependency.
7. **Operations:** diagnostics, health sensors, services, and optional dashboard support after the core integration is stable.

The exact supported source catalog will be documented before each source is implemented. A source is not considered supported merely because a value can be read from Home Assistant.

## Installation

There is no installable release yet. Once the integration has passed its development and validation gates, installation instructions will be published here and in HACS.

## Development and validation

Read the project handbook before contributing:

- [Agent and project rules](AGENTS.md)
- [Project scope](PROJECT_SCOPE.md)
- [Current status](CURRENT_STATUS.md)
- [Task checklist](TASK_CHECKLIST.md)
- [Roadmap](ROADMAP.md)
- [Development workflow](DEVELOPMENT_WORKFLOW.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Architecture decisions](docs/DECISIONS.md)
- [Security and privacy](docs/SECURITY_AND_PRIVACY.md)
- [Data source catalog](docs/DATA_SOURCES.md)
- [Testing strategy](docs/TESTING.md)

The intended CI gates are Python syntax/unit tests, Home Assistant validation (hassfest), and HACS validation. Exact workflows and supported Home Assistant versions will be documented when established.

## Project status

**Documentation bootstrap.** This repository currently contains the initial project handbook. Implementation, automated test coverage, CI, HACS validation, installation, and live Home Assistant testing are all pending.

## License

MIT. See [LICENSE](LICENSE) once added.
