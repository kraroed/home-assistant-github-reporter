# Home Assistant GitHub Reporter

A privacy-first Home Assistant custom integration for preparing and manually publishing selected, schema-validated Home Assistant diagnostic and operational reports to GitHub.

The current implementation includes an explicit local-only report-generation service and a separate, administrator-authorized manual upload service. Reports are currently limited to approved Core/integration version metadata. Uploads are create-only and never run during startup or automatically.

**Development status:** the implementation is merged into the public default branch. Final post-merge CI run [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) passed Home Assistant validation, both supported Python test legs (Core 2026.11.0 and 2026.12.4), and HACS validation. The repository is ready for installation through Marketplace → Add from link. A full catalog submission/release, live Home Assistant installation, and real report upload have not occurred.

See [README.md](README.md), [CURRENT_STATUS.md](CURRENT_STATUS.md), [PROJECT_SCOPE.md](PROJECT_SCOPE.md), [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md), and [docs/MARKETPLACE_READINESS.md](docs/MARKETPLACE_READINESS.md).
