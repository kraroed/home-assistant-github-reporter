"""Tests for safe, read-only GitHub repository validation."""

from __future__ import annotations

import pytest

from custom_components.github_reporter.github import (
    GitHubAuthenticationError,
    GitHubPermissionError,
    GitHubPublicRepositoryError,
    GitHubRepositoryNotFoundError,
    async_validate_repository,
    is_valid_branch,
    is_valid_report_directory,
)


class FakeResponse:
    """Minimal aiohttp response context manager."""

    def __init__(self, status: int, payload: dict) -> None:
        self.status = status
        self.payload = payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    async def json(self, content_type=None):
        return self.payload


class FakeSession:
    """Capture a request without network access."""

    def __init__(self, response: FakeResponse) -> None:
        self.response = response
        self.request = None

    def get(self, url, *, headers, timeout):
        self.request = {"url": url, "headers": headers, "timeout": timeout}
        return self.response


@pytest.mark.asyncio
async def test_validate_private_repository_with_push_access() -> None:
    session = FakeSession(
        FakeResponse(
            200,
            {
                "full_name": "sample-owner/home-assistant-reports",
                "private": True,
                "permissions": {"push": True},
            },
        )
    )

    await async_validate_repository(
        session, "sample-owner", "home-assistant-reports", "secret-token"
    )

    assert session.request["url"] == (
        "https://api.github.com/repos/sample-owner/home-assistant-reports"
    )
    assert session.request["headers"]["Authorization"] == "Bearer secret-token"
    assert session.request["headers"]["X-GitHub-Api-Version"] == "2022-11-28"


@pytest.mark.asyncio
async def test_validate_rejects_invalid_token() -> None:
    session = FakeSession(FakeResponse(401, {}))
    with pytest.raises(GitHubAuthenticationError):
        await async_validate_repository(session, "owner", "reports", "bad-token")


@pytest.mark.asyncio
async def test_validate_rejects_public_repository() -> None:
    session = FakeSession(
        FakeResponse(
            200,
            {
                "full_name": "owner/reports",
                "private": False,
                "permissions": {"push": True},
            },
        )
    )
    with pytest.raises(GitHubPublicRepositoryError):
        await async_validate_repository(session, "owner", "reports", "token")


@pytest.mark.asyncio
async def test_validate_rejects_missing_push_permission() -> None:
    session = FakeSession(
        FakeResponse(
            200,
            {
                "full_name": "owner/reports",
                "private": True,
                "permissions": {"pull": True},
            },
        )
    )
    with pytest.raises(GitHubPermissionError):
        await async_validate_repository(session, "owner", "reports", "token")


@pytest.mark.asyncio
async def test_validate_rejects_unsafe_repository_path() -> None:
    session = FakeSession(FakeResponse(200, {}))
    with pytest.raises(GitHubRepositoryNotFoundError):
        await async_validate_repository(session, "owner", "../reports", "token")
    assert session.request is None


@pytest.mark.parametrize("branch", ["main", "reports/2026", "release-v1"])
def test_valid_branch_names(branch: str) -> None:
    assert is_valid_branch(branch)


@pytest.mark.parametrize("branch", ["", "../main", "/main", "main/", "a//b", "a..b"])
def test_rejects_unsafe_branch_names(branch: str) -> None:
    assert not is_valid_branch(branch)


@pytest.mark.parametrize("directory", ["home-assistant-reports", "reports/daily"])
def test_valid_report_directories(directory: str) -> None:
    assert is_valid_report_directory(directory)


@pytest.mark.parametrize("directory", ["", "../reports", "/tmp/reports", "a//b"])
def test_rejects_unsafe_report_directories(directory: str) -> None:
    assert not is_valid_report_directory(directory)
