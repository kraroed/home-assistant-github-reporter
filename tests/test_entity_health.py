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


class State:
    def __init__(self, value: str) -> None:
        self.state = value

    def __getattr__(self, name: str):
        raise AssertionError(f"forbidden state attribute access: {name}")


@pytest.mark.asyncio
async def test_collects_only_four_aggregate_counts(hass) -> None:
    values = ["unavailable", "unknown", "on", "off", "unavailable"]
    hass.states.async_entity_ids_count = Mock(return_value=len(values))
    hass.states.async_all = Mock(return_value=[State(value) for value in values])

    result = await async_collect_entity_health(hass)

    assert isinstance(result, EntityHealthSuccess)
    assert result.counts.total_entities == 5
    assert result.counts.unavailable_entities == 2
    assert result.counts.unknown_entities == 1
    assert result.counts.other_entities == 2
    hass.states.async_entity_ids_count.assert_called_once_with()
    hass.states.async_all.assert_called_once_with()


@pytest.mark.asyncio
async def test_over_cap_does_not_enumerate(hass) -> None:
    from custom_components.github_reporter.report_v2 import MAX_ENTITY_COUNT

    hass.states.async_entity_ids_count = Mock(return_value=MAX_ENTITY_COUNT + 1)
    hass.states.async_all = Mock(side_effect=AssertionError("must not enumerate"))

    result = await async_collect_entity_health(hass)

    assert isinstance(result, EntityHealthRecordLimit)
    hass.states.async_all.assert_not_called()


@pytest.mark.asyncio
async def test_zero_states_are_valid(hass) -> None:
    hass.states.async_entity_ids_count = Mock(return_value=0)
    hass.states.async_all = Mock(return_value=[])

    result = await async_collect_entity_health(hass)

    assert isinstance(result, EntityHealthSuccess)
    assert result.counts.total_entities == 0
    assert result.counts.unavailable_entities == 0
    assert result.counts.unknown_entities == 0
    assert result.counts.other_entities == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("count,items", [
    (2, [State("on")]),
    (1, [State("on"), State("off")]),
    (1, [SimpleNamespace(state=object())]),
])
async def test_malformed_or_mismatched_enumeration_fails_closed(hass, count, items) -> None:
    hass.states.async_entity_ids_count = Mock(return_value=count)
    hass.states.async_all = Mock(return_value=items)

    result = await async_collect_entity_health(hass)

    assert isinstance(result, EntityHealthSourceError)


@pytest.mark.asyncio
async def test_preflight_failure_fails_closed_without_enumeration(hass) -> None:
    hass.states.async_entity_ids_count = Mock(side_effect=RuntimeError("private detail"))
    hass.states.async_all = Mock()

    result = await async_collect_entity_health(hass)

    assert isinstance(result, EntityHealthSourceError)
    hass.states.async_all.assert_not_called()


@pytest.mark.asyncio
async def test_state_property_failure_discards_all_counts(hass) -> None:
    class BrokenState:
        @property
        def state(self):
            raise RuntimeError("private state detail")

    hass.states.async_entity_ids_count = Mock(return_value=2)
    hass.states.async_all = Mock(return_value=[State("on"), BrokenState()])

    result = await async_collect_entity_health(hass)

    assert isinstance(result, EntityHealthSourceError)
