"""Privacy and resource-bound tests for aggregate-only state collection."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from custom_components.github_reporter.entity_health import (
    EntityHealthRecordLimit,
    EntityHealthSourceError,
    EntityHealthSuccess,
    async_collect_entity_health,
)
from custom_components.github_reporter.report_v2 import MAX_ENTITY_COUNT


class State:
    def __init__(self, value: str) -> None:
        self.state = value

    def __getattr__(self, name: str):
        raise AssertionError(f"forbidden state attribute access: {name}")


def fake_hass(count, items=None, *, preflight_error=None, enumeration_error=None):
    states = SimpleNamespace(
        async_entity_ids_count=Mock(
            side_effect=preflight_error if preflight_error is not None else None,
            return_value=count,
        ),
        async_all=Mock(
            side_effect=enumeration_error if enumeration_error is not None else None,
            return_value=list(items or []),
        ),
    )
    return SimpleNamespace(states=states)


@pytest.mark.asyncio
async def test_collects_only_four_aggregate_counts() -> None:
    values = ["unavailable", "unknown", "on", "off", "unavailable"]
    hass = fake_hass(len(values), [State(value) for value in values])
    result = await async_collect_entity_health(hass)
    assert isinstance(result, EntityHealthSuccess)
    assert result.counts.total_entities == 5
    assert result.counts.unavailable_entities == 2
    assert result.counts.unknown_entities == 1
    assert result.counts.other_entities == 2
    hass.states.async_entity_ids_count.assert_called_once_with()
    hass.states.async_all.assert_called_once_with()


@pytest.mark.asyncio
async def test_over_cap_does_not_enumerate() -> None:
    hass = fake_hass(MAX_ENTITY_COUNT + 1)
    result = await async_collect_entity_health(hass)
    assert isinstance(result, EntityHealthRecordLimit)
    hass.states.async_all.assert_not_called()


@pytest.mark.asyncio
async def test_zero_states_are_valid() -> None:
    hass = fake_hass(0, [])
    result = await async_collect_entity_health(hass)
    assert isinstance(result, EntityHealthSuccess)
    assert result.counts == type(result.counts)(0, 0, 0, 0)


@pytest.mark.asyncio
@pytest.mark.parametrize("count,items", [
    (2, [State("on")]),
    (1, [State("on"), State("off")]),
    (1, [SimpleNamespace(state=object())]),
])
async def test_malformed_or_mismatched_enumeration_fails_closed(count, items) -> None:
    result = await async_collect_entity_health(fake_hass(count, items))
    assert isinstance(result, EntityHealthSourceError)


@pytest.mark.asyncio
async def test_preflight_failure_fails_closed_without_enumeration() -> None:
    hass = fake_hass(1, preflight_error=RuntimeError("private detail"))
    result = await async_collect_entity_health(hass)
    assert isinstance(result, EntityHealthSourceError)
    hass.states.async_all.assert_not_called()


@pytest.mark.asyncio
async def test_enumeration_failure_fails_closed() -> None:
    hass = fake_hass(1, enumeration_error=RuntimeError("private detail"))
    result = await async_collect_entity_health(hass)
    assert isinstance(result, EntityHealthSourceError)


@pytest.mark.asyncio
async def test_state_property_failure_discards_all_counts() -> None:
    class BrokenState:
        @property
        def state(self):
            raise RuntimeError("private state detail")

    hass = fake_hass(2, [State("on"), BrokenState()])
    result = await async_collect_entity_health(hass)
    assert isinstance(result, EntityHealthSourceError)
