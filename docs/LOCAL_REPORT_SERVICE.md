# Local report-generation service

> **Superseding status — 2026-12-28:** The local-only service is implemented and exact-head CI passed in run `52391237345` on `7b7179926204229faef159b19e79122967228c1f`. Home Assistant validation and both Python matrix legs (Core 2026.11.0 and 2026.12.4) passed; HACS was skipped because the repository is private. Older pending/queued CI references below are historical. No live HA installation/invocation is claimed. Upload remains out of scope and separately gated.

**Status:** implemented in draft PR #6; corrected exact-head CI pending. Run `52390079083` passed Home Assistant validation but both Python legs failed in the multi-entry lifecycle test. The test now adds and sets up the first entry before adding the second, avoiding Home Assistant's automatic setup of entries already present when the integration first loads. The corrected branch head is `e7a51b557f38651d64446b131d028bb13f513b9a`; its exact-head run `52390928103` is queued. The service generates a report only after an explicit service call. It does not deliver or persist the result.

## Interface

- Domain/service: `github_reporter.generate_report`
- Response mode: `SupportsResponse.ONLY`
- Input: empty object; additional keys are rejected.
- Access: registered through Home Assistant's administrator-service helper. User-context callers must be administrators. Home Assistant's helper permits context-free system/automation calls; this is its native behavior and is not represented as an absolute caller restriction.
- Response: one JSON-native schema-v1 report containing only the Core version, this integration's version, report ID, UTC generation timestamp, source coverage, and omissions metadata.

## Execution boundary

On invocation, the handler calls the existing Core metadata adapter and passes its report through the shared strict serializer. The serializer validates the closed schema and enforces the 256 KiB UTF-8 ceiling. The canonical JSON is decoded to JSON-native values for the service response.

The handler does not read config-entry data, owner/repository/branch/report-directory settings, or credentials. It does not call GitHub, create files, retain report history, update entities, schedule work, or start background tasks. Setup only registers the service; it does not generate a report.

Adapter, validation, and serialization failures are converted to a generic `HomeAssistantError`; internal exception details and report contents are not included in the service error.

## Lifecycle

The integration tracks loaded config-entry IDs under its domain data. The first loaded entry registers the single domain-level service. Additional loaded entries reuse it. Unloading an entry removes only that entry from the set; the service is unregistered when the final entry unloads. A call after final unload therefore cannot invoke the report builder.

## Validation plan

Automated tests cover setup without generation, valid JSON-native response, fresh report IDs, rejection of extra fields, user-context administrator enforcement, safe error conversion, absence of config-entry enumeration, and multi-entry registration/unload behavior. The full test suite and Home Assistant validation must pass on Core 2026.11.0 and 2026.12.4. Live installation and invocation in the user's Home Assistant instance remain a separate explicit approval gate.


## Initial CI correction
The first PR #6 CI run exposed that Home Assistant's integration manifest version is an `AwesomeVersion` object rather than a built-in string. The adapter now explicitly converts that scalar to text before passing it to the typed report builder. A later CI run showed that adding both entries before setting up the first caused Home Assistant to load both as part of initial integration setup; explicitly setting up the second then failed because it was already loaded. The lifecycle test now adds the second entry only after the first has completed setup. Both Python matrix legs and Home Assistant validation must pass on the corrected exact head before the service is considered CI-validated.
