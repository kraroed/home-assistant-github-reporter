"""Read-only GitHub repository validation helpers."""

from __future__ import annotations

import asyncio
import re
from typing import Any

import aiohttp

from .const import GITHUB_API_BASE, GITHUB_API_VERSION, REQUEST_TIMEOUT_SECONDS

_OWNER_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
_REPOSITORY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")
_PATH_SEGMENT_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class GitHubValidationError(Exception):
    """Base class for safe validation failures."""


class GitHubAuthenticationError(GitHubValidationError):
    """The token is invalid, expired, or revoked."""


class GitHubRepositoryNotFoundError(GitHubValidationError):
    """The repository does not exist or is not visible to this token."""


class GitHubPermissionError(GitHubValidationError):
    """The token cannot push to the selected repository."""


class GitHubPublicRepositoryError(GitHubValidationError):
    """The first validation destination must be private."""


class GitHubConnectionError(GitHubValidationError):
    """GitHub could not be reached or returned an unusable response."""


def is_valid_owner(owner: str) -> bool:
    """Return whether owner is a single safe GitHub account/organization name."""
    return bool(_OWNER_PATTERN.fullmatch(owner))


def is_valid_repository(repository: str) -> bool:
    """Return whether repository is a single safe GitHub repository name."""
    return bool(_REPOSITORY_PATTERN.fullmatch(repository)) and repository not in {".", ".."}


def is_valid_branch(branch: str) -> bool:
    """Reject unsafe Git refs before they can become upload targets."""
    if (
        not branch
        or len(branch) > 100
        or branch.startswith("/")
        or branch.endswith("/")
        or branch.endswith(".")
        or ".." in branch
        or "//" in branch
        or "@{" in branch
    ):
        return False
    parts = branch.split("/")
    return all(
        _PATH_SEGMENT_PATTERN.fullmatch(part) and not part.endswith(".lock")
        for part in parts
    )


def is_valid_report_directory(directory: str) -> bool:
    """Allow only safe relative path segments for the report directory."""
    if (
        not directory
        or len(directory) > 200
        or directory.startswith("/")
        or directory.endswith("/")
    ):
        return False
    return all(
        _PATH_SEGMENT_PATTERN.fullmatch(part) and part not in {".", ".."}
        for part in directory.split("/")
    )


async def async_validate_repository(
    session: aiohttp.ClientSession,
    owner: str,
    repository: str,
    token: str,
) -> None:
    """Validate private-repository visibility and push access without writing."""
    if not is_valid_owner(owner) or not is_valid_repository(repository):
        raise GitHubRepositoryNotFoundError

    url = f"{GITHUB_API_BASE}/repos/{owner}/{repository}"
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": GITHUB_API_VERSION,
        "User-Agent": "Home-Assistant-GitHub-Reporter",
    }

    try:
        async with session.get(
            url,
            headers=headers,
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS),
        ) as response:
            if response.status == 401:
                raise GitHubAuthenticationError
            if response.status == 404:
                raise GitHubRepositoryNotFoundError
            if response.status == 403:
                raise GitHubPermissionError
            if response.status != 200:
                raise GitHubConnectionError
            payload: Any = await response.json(content_type=None)
    except GitHubValidationError:
        raise
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
        raise GitHubConnectionError from err

    if not isinstance(payload, dict):
        raise GitHubConnectionError
    full_name = payload.get("full_name")
    if not isinstance(full_name, str) or full_name.casefold() != f"{owner}/{repository}".casefold():
        raise GitHubRepositoryNotFoundError
    if payload.get("private") is not True:
        raise GitHubPublicRepositoryError
    permissions = payload.get("permissions")
    if not isinstance(permissions, dict) or permissions.get("push") is not True:
        raise GitHubPermissionError
