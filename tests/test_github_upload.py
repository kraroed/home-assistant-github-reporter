"""Mocked transport and destination tests for manual GitHub report uploads."""

from __future__ import annotations

import asyncio
import base64
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from homeassistant.core import Context
from homeassistant.exceptions import Unauthorized
from pytest_homeassistant.common import MockConfigEntry

from custom_components.github_reporter.const import DOMAIN, SERVICE_UPLOAD_REPORT
from custom_components.github_reporter.github_upload import UploadError, async_upload_report
from custom_components.github_reporter.report import SCHEMA_ID, SCHEMA_ID_V2
from custom_components.github_reporter.report_builder_v2 import build_report_v2


def _report() -> dict:
    return {
        "schema_id": SCHEMA_ID,
        "schema_version": 1,
        "report_id": str(uuid4()),
        "generated_at": datetime(2026, 12, 28, 18, 0, tzinfo=timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
        "home_assistant": {"core_version": "2026.12.4"},
        "reporter": {"integration_version": "0.1.0"},
        "source_coverage": [{"source_id": "core_metadata", "status": "collected"}],
        "omissions": [],
    }


def _entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        data={"owner": "selected-owner", "repository": "selected-repo", "token": "secret-token"},
        options={"branch": "reports", "report_directory": "ha-reports"},
        title="selected-owner/selected-repo",
    )


class _Response:
    def __init__(self, status: int, payload: dict | None = None) -> None:
        self.status = status
        self.payload = payload or {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return None

    async def json(self, content_type=None):
        return self.payload


class _MalformedJsonResponse(_Response):
    """Response whose JSON body cannot be decoded."""

    async def json(self, content_type=None):
        raise ValueError("malformed JSON")


def _success_payload(path: str) -> dict:
    return {
        "content": {"path": path, "sha": "blob-sha"},
        "commit": {"sha": "commit-sha"},
    }


def _existing_payload(report: dict, path: str, *, different: bool = False) -> dict:
    from custom_components.github_reporter.report import serialize_report

    raw = serialize_report(report)
    if different:
        raw += b" "
    return {
        "path": path,
        "sha": "blob-sha",
        "content": base64.b64encode(raw).decode("ascii"),
    }


@pytest.mark.asyncio
async def test_create_only_upload_returns_fixed_metadata_and_never_sends_sha(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    path = f"ha-reports/v1/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.return_value = _Response(201, _success_payload(path))

    with patch(
        "custom_components.github_reporter.github_upload.async_get_clientsession",
        return_value=session,
    ):
        result = await async_upload_report(hass, entry, report)

    assert result == {
        "destination": "selected-owner/selected-repo",
        "branch": "reports",
        "path": path,
        "report_id": report["report_id"],
        "content_sha": "blob-sha",
        "commit_sha": "commit-sha",
    }
    session.put.assert_called_once()
    assert "sha" not in session.put.call_args.kwargs["json"]
    session.get.assert_not_called()
    assert session.put.call_args.args[0].startswith("https://api.github.com/")


@pytest.mark.asyncio
async def test_conflict_with_exact_existing_bytes_is_idempotent(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    path = f"ha-reports/v1/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.return_value = _Response(422)
    session.get.return_value = _Response(200, _existing_payload(report, path))

    with patch(
        "custom_components.github_reporter.github_upload.async_get_clientsession",
        return_value=session,
    ):
        result = await async_upload_report(hass, entry, report)

    assert result["path"] == path
    session.put.assert_called_once()
    session.get.assert_called_once()
    assert session.get.call_args.kwargs["params"] == {"ref": "reports"}


@pytest.mark.asyncio
async def test_conflict_with_different_existing_bytes_is_rejected(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    path = f"ha-reports/v1/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.return_value = _Response(409)
    session.get.return_value = _Response(200, _existing_payload(report, path, different=True))

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="different report"),
    ):
        await async_upload_report(hass, entry, report)

    session.put.assert_called_once()
    session.get.assert_called_once()


@pytest.mark.asyncio
async def test_timeout_after_commit_verifies_exact_bytes_without_retry(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    path = f"ha-reports/v1/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.side_effect = asyncio.TimeoutError
    session.get.return_value = _Response(200, _existing_payload(report, path))

    with patch(
        "custom_components.github_reporter.github_upload.async_get_clientsession",
        return_value=session,
    ):
        result = await async_upload_report(hass, entry, report)

    assert result["content_sha"] == "blob-sha"
    session.put.assert_called_once()
    session.get.assert_called_once()


@pytest.mark.asyncio
async def test_ambiguous_put_with_missing_file_is_unknown_and_not_retried(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    session = MagicMock()
    session.put.return_value = _Response(500)
    session.get.return_value = _Response(404)

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="outcome is unknown"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_called_once()
    session.get.assert_called_once()


@pytest.mark.asyncio
async def test_422_with_missing_file_is_a_safe_rejection(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    session = MagicMock()
    session.put.return_value = _Response(422)
    session.get.return_value = _Response(404)

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="no matching file"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_called_once()
    session.get.assert_called_once()


@pytest.mark.asyncio
async def test_invalid_report_is_rejected_before_network(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    session = MagicMock()

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="supplied report is invalid"),
    ):
        await async_upload_report(hass, entry, {"report_id": "not-a-report"})

    session.put.assert_not_called()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_invalid_persisted_destination_is_rejected_before_network(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"owner": "../unsafe", "repository": "repo", "token": "secret"},
        options={"branch": "main", "report_directory": "ha-reports"},
        title="invalid",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    session = MagicMock()

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="invalid settings"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_not_called()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_upload_service_rejects_missing_authenticated_user_context(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with pytest.raises(Unauthorized):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_UPLOAD_REPORT,
            {"config_entry": entry.entry_id, "report": _report()},
            blocking=True,
            return_response=True,
            context=Context(),
        )


@pytest.mark.asyncio
async def test_unexpected_200_is_verified_not_assumed_success(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    path = f"ha-reports/v1/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.return_value = _Response(200)
    session.get.return_value = _Response(200, _existing_payload(report, path))

    with patch(
        "custom_components.github_reporter.github_upload.async_get_clientsession",
        return_value=session,
    ):
        result = await async_upload_report(hass, entry, report)

    assert result["content_sha"] == "blob-sha"
    assert "commit_sha" not in result
    session.put.assert_called_once()
    session.get.assert_called_once()


@pytest.mark.asyncio
async def test_verification_failure_returns_unknown_without_second_put(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    session = MagicMock()
    session.put.return_value = _Response(500)
    session.get.side_effect = asyncio.TimeoutError

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="outcome is unknown"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_called_once()
    session.get.assert_called_once()


@pytest.mark.asyncio
async def test_unloaded_destination_is_rejected_before_network(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    session = MagicMock()

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="not available"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_not_called()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_authenticated_administrator_can_invoke_upload_service(hass, hass_admin_user):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    response = {
        "destination": "selected-owner/selected-repo",
        "branch": "reports",
        "path": "ha-reports/v1/2026/12/28/report.json",
        "report_id": "report-id",
        "content_sha": "blob-sha",
        "commit_sha": "commit-sha",
    }
    report = _report()
    with patch(
        "custom_components.github_reporter.services.async_upload_report",
        return_value=response,
    ) as upload:
        result = await hass.services.async_call(
            DOMAIN,
            SERVICE_UPLOAD_REPORT,
            {"config_entry": entry.entry_id, "report": report},
            blocking=True,
            return_response=True,
            context=Context(user_id=hass_admin_user.id),
        )

    assert result == response
    upload.assert_awaited_once_with(hass, entry, report)


@pytest.mark.asyncio
async def test_non_admin_cannot_invoke_upload_service(hass, hass_read_only_user):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with (
        patch(
            "custom_components.github_reporter.services.async_upload_report",
        ) as upload,
        pytest.raises(Unauthorized),
    ):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_UPLOAD_REPORT,
            {"config_entry": entry.entry_id, "report": _report()},
            blocking=True,
            return_response=True,
            context=Context(user_id=hass_read_only_user.id),
        )

    upload.assert_not_called()


@pytest.mark.parametrize(
    ("data", "options"),
    [
        ({"owner": "../bad", "repository": "repo", "token": "token"}, {"branch": "main", "report_directory": "reports"}),
        ({"owner": "owner", "repository": "../bad", "token": "token"}, {"branch": "main", "report_directory": "reports"}),
        ({"owner": "owner", "repository": "repo", "token": " "}, {"branch": "main", "report_directory": "reports"}),
        ({"owner": "owner", "repository": "repo", "token": "token"}, {"branch": "../bad", "report_directory": "reports"}),
        ({"owner": "owner", "repository": "repo", "token": "token"}, {"branch": "main", "report_directory": "../bad"}),
    ],
)
@pytest.mark.asyncio
async def test_each_malformed_persisted_destination_field_is_rejected(hass, data, options):
    entry = MockConfigEntry(domain=DOMAIN, data=data, options=options, title="invalid")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    session = MagicMock()

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="invalid settings"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_not_called()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_destination_from_another_integration_is_rejected(hass):
    entry = MockConfigEntry(
        domain="another_integration",
        data={"owner": "owner", "repository": "repo", "token": "secret"},
        options={"branch": "main", "report_directory": "reports"},
        title="not a reporter entry",
    )
    session = MagicMock()

    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="not available"),
    ):
        await async_upload_report(hass, entry, _report())

    session.put.assert_not_called()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_malformed_created_response_is_verified_once(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    path = f"ha-reports/v1/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.return_value = _MalformedJsonResponse(201)
    session.get.return_value = _Response(200, _existing_payload(report, path))

    with patch(
        "custom_components.github_reporter.github_upload.async_get_clientsession",
        return_value=session,
    ):
        result = await async_upload_report(hass, entry, report)

    assert result["path"] == path
    session.put.assert_called_once()
    session.get.assert_called_once()
    assert session.put.call_args.kwargs["allow_redirects"] is False
    assert session.get.call_args.kwargs["allow_redirects"] is False



@pytest.mark.asyncio
async def test_schema_v2_upload_uses_fixed_v2_partition(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = build_report_v2(
        "2026.12.4", "0.1.0",
        generated_at=datetime(2026, 12, 28, 18, 0, tzinfo=timezone.utc),
    )
    path = f"ha-reports/v2/2026/12/28/{report['report_id']}.json"
    session = MagicMock()
    session.put.return_value = _Response(201, _success_payload(path))
    with patch(
        "custom_components.github_reporter.github_upload.async_get_clientsession",
        return_value=session,
    ):
        result = await async_upload_report(hass, entry, report)
    assert result["path"] == path
    session.put.assert_called_once()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_unknown_schema_version_is_rejected_before_network(hass):
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    report = _report()
    report["schema_id"] = SCHEMA_ID_V2
    report["schema_version"] = 99
    session = MagicMock()
    with (
        patch(
            "custom_components.github_reporter.github_upload.async_get_clientsession",
            return_value=session,
        ),
        pytest.raises(UploadError, match="supplied report is invalid"),
    ):
        await async_upload_report(hass, entry, report)
    session.put.assert_not_called()
    session.get.assert_not_called()
