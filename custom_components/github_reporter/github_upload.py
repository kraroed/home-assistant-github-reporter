"""Create-only, manually invoked GitHub report delivery."""

from __future__ import annotations

import asyncio
import base64
import json
from datetime import datetime
from urllib.parse import quote
from uuid import UUID

import aiohttp

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_BRANCH,
    CONF_OWNER,
    CONF_REPORT_DIRECTORY,
    CONF_REPOSITORY,
    CONF_TOKEN,
    GITHUB_API_BASE,
    GITHUB_API_VERSION,
    REQUEST_TIMEOUT_SECONDS,
)
from .github import (
    is_valid_branch,
    is_valid_owner,
    is_valid_report_directory,
    is_valid_repository,
)
from .report import SCHEMA_ID, SCHEMA_ID_V2, SCHEMA_VERSION_V2, serialize_report


class UploadError(HomeAssistantError):
    """A safe, user-facing upload failure without remote response details."""


def _destination(entry: ConfigEntry) -> tuple[str, str, str, str, str]:
    """Resolve and revalidate only the selected loaded config entry."""
    if entry.domain != "github_reporter" or entry.state is not ConfigEntryState.LOADED:
        raise UploadError("Selected report destination is not available")

    owner = entry.data.get(CONF_OWNER)
    repository = entry.data.get(CONF_REPOSITORY)
    token = entry.data.get(CONF_TOKEN)
    branch = entry.options.get(CONF_BRANCH, "main")
    directory = entry.options.get(CONF_REPORT_DIRECTORY, "home-assistant-reports")

    if (
        type(owner) is not str
        or not is_valid_owner(owner)
        or type(repository) is not str
        or not is_valid_repository(repository)
        or type(token) is not str
        or not token.strip()
        or len(token) > 512
        or type(branch) is not str
        or not is_valid_branch(branch)
        or type(directory) is not str
        or not is_valid_report_directory(directory)
    ):
        raise UploadError("Selected report destination has invalid settings")

    return owner, repository, token, branch, directory


def _report_path(directory: str, report: dict) -> str:
    """Build a deterministic date-partitioned path from the validated report."""
    version_path = {
        (SCHEMA_ID, 1): "v1",
        (SCHEMA_ID_V2, SCHEMA_VERSION_V2): "v2",
    }.get((report.get("schema_id"), report.get("schema_version")))
    if version_path is None:
        raise UploadError("The supplied report has an unsupported schema version")
    report_id = str(UUID(report["report_id"]))
    generated_at = datetime.fromisoformat(report["generated_at"].replace("Z", "+00:00"))
    return f"{directory}/{version_path}/{generated_at:%Y/%m/%d}/{report_id}.json"


def _headers(token: str) -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": GITHUB_API_VERSION,
        "User-Agent": "Home-Assistant-GitHub-Reporter",
    }


async def _verify_existing(
    session: aiohttp.ClientSession,
    url: str,
    headers: dict[str, str],
    expected: bytes,
    branch: str,
) -> tuple[str, str | None] | None:
    """Perform the single permitted verification GET; return exact blob metadata."""
    async with session.get(
        url,
        headers=headers,
        timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS),
        params={"ref": branch},
        allow_redirects=False,
    ) as response:
        if response.status == 404:
            return None
        if response.status != 200:
            raise UploadError("Upload outcome could not be verified")
        payload = await response.json(content_type=None)
        if not isinstance(payload, dict) or not isinstance(payload.get("content"), str):
            raise UploadError("Upload outcome could not be verified")
        encoded = "".join(payload["content"].split())
        try:
            actual = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError):
            raise UploadError("Upload outcome could not be verified") from None
        if actual != expected:
            raise UploadError("A different report already exists at the target path")
        content = payload.get("sha")
        commit = payload.get("commit")
        commit_sha = commit.get("sha") if isinstance(commit, dict) else None
        if not isinstance(content, str):
            raise UploadError("Upload outcome could not be verified")
        return content, commit_sha if isinstance(commit_sha, str) else None


async def async_upload_report(
    hass: HomeAssistant, entry: ConfigEntry, report: object
) -> dict[str, str]:
    """Validate and create one report file; never overwrite or automatically retry."""
    owner, repository, token, branch, directory = _destination(entry)
    try:
        payload = serialize_report(report)
    except (TypeError, ValueError) as err:
        raise UploadError("The supplied report is invalid") from err

    # serialize_report validates the closed schema and byte ceiling before HTTP.
    document = json.loads(payload)
    path = _report_path(directory, document)
    encoded_path = "/".join(quote(part, safe="") for part in path.split("/"))
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repository}/contents/{encoded_path}"
    headers = _headers(token)
    request_body = {
        "message": f"Add Home Assistant report {document['report_id']}",
        "content": base64.b64encode(payload).decode("ascii"),
        "branch": branch,
    }
    session = async_get_clientsession(hass)

    ambiguous = False
    status = None
    response_payload = None
    try:
        async with session.put(
            url,
            headers=headers,
            json=request_body,
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS),
            allow_redirects=False,
        ) as response:
            status = response.status
            if status in (409, 422):
                ambiguous = True
            elif status == 201:
                response_payload = await response.json(content_type=None)
            elif status == 200:
                ambiguous = True
            elif status >= 500:
                ambiguous = True
            else:
                raise UploadError("GitHub rejected the report upload")
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        # A malformed/unreadable 201 response may follow a committed write.
        # Verify the target once instead of incorrectly reporting a safe rejection.
        ambiguous = True

    if status == 201 and isinstance(response_payload, dict):
        content = response_payload.get("content")
        commit = response_payload.get("commit")
        returned_path = content.get("path") if isinstance(content, dict) else None
        content_sha = content.get("sha") if isinstance(content, dict) else None
        commit_sha = commit.get("sha") if isinstance(commit, dict) else None
        if returned_path == path and isinstance(content_sha, str) and bool(content_sha) and isinstance(commit_sha, str) and bool(commit_sha):
            return {
                "destination": f"{owner}/{repository}",
                "branch": branch,
                "path": path,
                "report_id": document["report_id"],
                "content_sha": content_sha,
                "commit_sha": commit_sha,
            }
        ambiguous = True

    if ambiguous:
        try:
            verified = await _verify_existing(session, url, headers, payload, branch)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            raise UploadError("Upload outcome is unknown; do not retry automatically") from None
        if verified is not None:
            content_sha, commit_sha = verified
            result = {
                "destination": f"{owner}/{repository}",
                "branch": branch,
                "path": path,
                "report_id": document["report_id"],
                "content_sha": content_sha,
            }
            if commit_sha is not None:
                result["commit_sha"] = commit_sha
            return result
        if status in (409, 422):
            raise UploadError("GitHub rejected the report upload; no matching file was found")
        raise UploadError("Upload outcome is unknown; do not retry automatically")

    raise UploadError("GitHub rejected the report upload")
