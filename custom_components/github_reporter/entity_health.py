"""Privacy-bounded, aggregate-only Home Assistant state collection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN

from .report_v2 import MAX_ENTITY_COUNT


@dataclass(frozen=True, slots=True)
class EntityHealthCounts:
    """Only the four permitted aggregate values."""

    total_entities: int
    unavailable_entities: int
    unknown_entities: int
    other_entities: int


@dataclass(frozen=True, slots=True)
class EntityHealthSuccess:
    """A complete aggregate result."""

    counts: EntityHealthCounts


@dataclass(frozen=True, slots=True)
class EntityHealthRecordLimit:
    """The preflight count exceeded the configured cap."""


@dataclass(frozen=True, slots=True)
class EntityHealthSourceError:
    """Collection failed closed; no partial counts are retained."""


EntityHealthOutcome: TypeAlias = (
    EntityHealthSuccess | EntityHealthRecordLimit | EntityHealthSourceError
)


async def async_collect_entity_health(hass: object) -> EntityHealthOutcome:
    """Collect four scalar counts without retaining or exposing entity details.

    The preflight and enumeration calls are adjacent and synchronous. No await,
    yield, logging, or per-entity attribute access occurs between them.
    """
    try:
        states = hass.states
        expected_count = states.async_entity_ids_count()
        if type(expected_count) is not int or expected_count < 0:
            return EntityHealthSourceError()
        if expected_count > MAX_ENTITY_COUNT:
            return EntityHealthRecordLimit()

        # Deliberately do not insert an await/yield between preflight and this call.
        all_states = states.async_all()
        if len(all_states) != expected_count:
            return EntityHealthSourceError()

        unavailable = 0
        unknown = 0
        other = 0
        for item in all_states:
            value = item.state
            if type(value) is not str:
                return EntityHealthSourceError()
            if value == STATE_UNAVAILABLE:
                unavailable += 1
            elif value == STATE_UNKNOWN:
                unknown += 1
            else:
                other += 1

        counts = EntityHealthCounts(
            total_entities=expected_count,
            unavailable_entities=unavailable,
            unknown_entities=unknown,
            other_entities=other,
        )
        return EntityHealthSuccess(counts)
    except Exception:
        # Never preserve exception text or partial aggregation state.
        return EntityHealthSourceError()
