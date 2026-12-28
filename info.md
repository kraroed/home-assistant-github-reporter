# Home Assistant GitHub Reporter

A privacy-first Home Assistant custom integration for preparing and manually publishing selected, schema-validated Home Assistant diagnostic and operational reports to GitHub.

The current implementation includes an explicit local-only report-generation service and a separate, administrator-authorized manual upload service. Reports are currently limited to approved Core/integration version metadata. Uploads are create-only and never run during startup or automatically.

**Development status:** implementation and mocked tests are on open draft pull requests. The latest PR #7 head passed Home Assistant validation and both supported Python test legs. HACS validation remains skipped because the repository is private. The integration is not yet installable from Marketplace: the repository is private and the current default branch does not yet contain the integration.

See [README.md](README.md), [CURRENT_STATUS.md](CURRENT_STATUS.md), [PROJECT_SCOPE.md](PROJECT_SCOPE.md), [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md), and [docs/MARKETPLACE_READINESS.md](docs/MARKETPLACE_READINESS.md).
