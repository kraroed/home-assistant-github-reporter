# Architecture decision records

This file records decisions and their status. Revisit a decision only with new evidence and update the rationale and affected docs.

## ADR-001 — Home Assistant-only product boundary
**Status:** Accepted.

The reporter collects and publishes Home Assistant diagnostic and operational information only. It is not a generic reporting framework. Multiple repositories/profiles are destinations for Home Assistant reports, not for unrelated software projects. RustGIS and non-Home-Assistant projects are out of scope.

## ADR-002 — One config entry per GitHub repository destination
**Status:** Accepted for the first implementation; review if Home Assistant subentry support materially improves usability.

Each config entry represents one destination repository and its scoped credential. This allows users to add multiple destinations through the normal integration UI without implementing repeatable config subentries in the initial release.

**Consequence:** credentials may be repeated when the same token is deliberately used for multiple destinations. Prefer a token restricted to the one destination repository.

## ADR-003 — Fine-grained personal access token for the first release
**Status:** Accepted provisionally.

Use a fine-grained GitHub personal access token scoped to the selected repository and Contents: write. The GitHub Contents API create/update endpoint documents Contents repository permission: write for fine-grained tokens. Do not request Workflows permission or any issue, pull-request, administration, or release permissions.

**Rationale:** a user-owned HA installation and one-repository write path do not initially justify the operational complexity of registering and maintaining a GitHub App. Revisit GitHub App auth if broader distribution, token lifecycle, or multi-user administration makes it materially better.

**Consequence:** document token creation, repository selection, expiry, rotation, and revocation. Never ask users to paste tokens into chat or reports.

## ADR-004 — Credentials in config-entry data; preferences in options
**Status:** Accepted.

Store required credentials in config-entry `data`. Store optional source selection, report path, branch, format, and schedule in `options`. Implement reauthentication for invalid/expired credentials and reload behavior appropriate to options changes.

**Rationale:** this follows current Home Assistant config-entry and options-flow guidance.

## ADR-005 — Manual report upload before automation
**Status:** Accepted for the first vertical slice.

The first working report pipeline is manually triggered. Configuring a destination, enabling the integration, HA startup, and HA restart must not upload diagnostic content. Scheduling and event-triggered uploads are later phases, each opt-in.

**Rationale:** prove collection, privacy, destination validation, and upload behavior under user supervision before adding autonomous delivery.

## ADR-006 — Separate local diagnostics redaction and outbound report pipeline
**Status:** Accepted.

Use Home Assistant's diagnostics redaction helper for the integration's own downloadable diagnostics. Independently enforce a source/field allowlist, schema validation, redaction, and payload bounds for reports uploaded to GitHub. Neither path may expose the credential.

**Rationale:** the built-in diagnostics export and the product's outbound report are distinct data flows with different threat surfaces.

## ADR-007 — Minimal first report
**Status:** Accepted; narrowed into the versioned v1 contract below.

Start with Core version, reporter version, report timestamp, and source coverage/omissions. Add Supervisor, OS, integrations, entities, automations, devices, backups, and recorder only after their stable supported interfaces and privacy contracts are documented and tested.

## ADR-008 — Private repository destination for the initial validation
**Status:** Accepted for development validation; public-destination product support remains undecided.

All first live uploads must target a private test repository. Do not add public-destination support until disclosure, config UX, and irreversible-publication risks are explicitly reviewed.

## ADR-009 — Strict minimal JSON report schema v1
**Status:** Accepted for the first report contract; implementation pending.

The first report is JSON-only and contains a fixed schema identifier/version, random UUIDv4 report ID, UTC generation timestamp, Home Assistant Core version, reporter integration version, source coverage, and bounded omission metadata. Version 1 permits only the `core_metadata` source. Coverage statuses and omission reasons are fixed enums.

Every object rejects unknown properties. No free-text fields, arbitrary extension maps, raw Home Assistant objects, entity/device identifiers, user labels, addresses, coordinates, raw configuration, logs, or arbitrary attributes are allowed. The final UTF-8 JSON payload is limited to 256 KiB. Invalid or unknown input is rejected, not silently copied, coerced, or dropped.

**Rationale:** a deliberately small and closed contract is easier to audit and test than an extensible generic diagnostic envelope. New data sources require an explicit schema/privacy review and a schema revision where compatibility requires it.

**Normative artifacts:** `docs/REPORT_SCHEMA.md` and `docs/schemas/report-v1.schema.json`.

## ADR-010 — Explicit local report generation before delivery
**Status:** Proposed; implementation not authorized by this design alone.

The first user-facing report action should generate one minimal schema-v1 Core metadata report only when explicitly invoked by an administrator. The proposed interface is an administrator-only Home Assistant action registered with `async_register_admin_service` and `SupportsResponse.ONLY`, returning a JSON-serializable report response. It must reject extra input, not write a file, retain the report, read destination credentials, make a network request, or run during setup/startup/reload. A single domain-level registration must be lifecycle-managed across multiple config entries. GitHub upload remains a separate later action and approval gate.

**Rationale:** let the user inspect the exact bounded report locally before any delivery mechanism is implemented. This preserves a clean separation between data construction and publication.

**Compatibility decision:** supported minimum Home Assistant Core 2026.11.0 / Python 3.14.2 or newer; the second tested release is Core 2026.12.4. The 2026.11.0 source tag contains `SupportsResponse.ONLY` and `async_register_admin_service`, and requires Python >=3.14.2. Exact-head CI run `52388503976` on PR #5 head `8af0c855e35428ef0578d2bb679b35e7477b612d` passed both version-matched Python test legs and Home Assistant validation. CI pins `habluetooth` to the matching Core manifest versions. HACS was skipped because the repository is private.

**Implementation gates:** verify the API and lifecycle contracts, then implement lifecycle and response tests in a separate draft PR. Live HA installation and GitHub upload remain separate approval gates.

**Normative design:** `docs/MANUAL_REPORT_GENERATION.md`.

## Official references
- [Home Assistant config entries](https://developers.home-assistant.io/docs/core/integration/config_entries/)
- [Home Assistant options flow](https://developers.home-assistant.io/docs/core/integration/options_flow/)
- [Home Assistant diagnostics](https://developers.home-assistant.io/docs/core/integration/diagnostics/)
- [GitHub Contents API](https://docs.github.com/en/rest/repos/contents)
- [GitHub fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
