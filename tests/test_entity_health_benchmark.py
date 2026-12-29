"""Manual, reproducible HA Core benchmark for aggregate entity-health collection."""

from __future__ import annotations

import json
import os
import platform
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

import pytest

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN, __version__ as CORE_VERSION

from custom_components.github_reporter.entity_health import (
    EntityHealthRecordLimit,
    EntityHealthSuccess,
    async_collect_entity_health,
)


if os.environ.get("RUN_ENTITY_HEALTH_BENCHMARK") != "1":
    pytest.skip("manual benchmark workflow only", allow_module_level=True)



@pytest.mark.asyncio
async def test_entity_health_benchmark(hass, monkeypatch: pytest.MonkeyPatch) -> None:
    """Measure real StateMachine collection; no timing thresholds are asserted."""
    baseline = hass.states.async_entity_ids_count()
    owned_ids: list[str] = []
    measurements: list[dict[str, object]] = []

    for size in (0, 1_000, 10_000, 20_000):
        for entity_id in owned_ids:
            hass.states.async_remove(entity_id)
        owned_ids = []
        for index in range(size):
            entity_id = f"sensor.reporter_benchmark_{index:05d}"
            value = (
                STATE_UNAVAILABLE if index % 17 == 0
                else STATE_UNKNOWN if index % 13 == 0
                else "on"
            )
            hass.states.async_set(entity_id, value)
            owned_ids.append(entity_id)

        expected = baseline + size
        assert hass.states.async_entity_ids_count() == expected

        for _ in range(2):
            warmup = await async_collect_entity_health(hass)
            assert isinstance(warmup, EntityHealthSuccess)
            assert warmup.counts.total_entities == expected

        raw: list[dict[str, float]] = []
        for _ in range(10):
            start = time.perf_counter()
            count = hass.states.async_entity_ids_count()
            preflight_seconds = time.perf_counter() - start
            assert count == expected

            start = time.perf_counter()
            states = hass.states.async_all()
            enumeration_seconds = time.perf_counter() - start
            assert len(states) == expected

            start = time.perf_counter()
            unavailable = 0
            unknown = 0
            other = 0
            for state in states:
                value = state.state
                if value == STATE_UNAVAILABLE:
                    unavailable += 1
                elif value == STATE_UNKNOWN:
                    unknown += 1
                else:
                    other += 1
            aggregation_seconds = time.perf_counter() - start
            assert unavailable + unknown + other == expected

            start = time.perf_counter()
            outcome = await async_collect_entity_health(hass)
            end_to_end_seconds = time.perf_counter() - start
            assert isinstance(outcome, EntityHealthSuccess)
            assert outcome.counts.total_entities == expected
            assert (
                outcome.counts.unavailable_entities
                + outcome.counts.unknown_entities
                + outcome.counts.other_entities
                == expected
            )
            raw.append({
                "preflight_seconds": preflight_seconds,
                "enumeration_seconds": enumeration_seconds,
                "aggregation_seconds": aggregation_seconds,
                "end_to_end_seconds": end_to_end_seconds,
            })

        tracemalloc.start()
        memory_outcome = await async_collect_entity_health(hass)
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        assert isinstance(memory_outcome, EntityHealthSuccess)

        summary: dict[str, object] = {}
        for key in raw[0]:
            values = [item[key] for item in raw]
            summary[key] = {
                "median_seconds": statistics.median(values),
                "maximum_seconds": max(values),
                "raw_seconds": values,
            }
        measurements.append({
            "requested_state_count": size,
            "observed_state_count": expected,
            "peak_additional_bytes_one_collection": peak_bytes,
            "timings": summary,
        })

    # A real state machine above the cap must return the controlled limit
    # outcome without invoking async_all. The class patch is scoped/restored.
    for entity_id in owned_ids:
        hass.states.async_remove(entity_id)
    owned_ids = []
    for index in range(20_001):
        entity_id = f"sensor.reporter_benchmark_over_cap_{index:05d}"
        hass.states.async_set(entity_id, "on")
        owned_ids.append(entity_id)
    assert hass.states.async_entity_ids_count() > 20_000

    def forbidden_enumeration(_self, *args, **kwargs):
        raise AssertionError("async_all must not be called above the cap")

    monkeypatch.setattr(type(hass.states), "async_all", forbidden_enumeration)
    over_cap = await async_collect_entity_health(hass)
    assert isinstance(over_cap, EntityHealthRecordLimit)

    result = {
        "benchmark": "aggregate_entity_health",
        "home_assistant_core_version": CORE_VERSION,
        "matrix_core_version": os.environ.get("HA_CORE_VERSION"),
        "python_version": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "runner_os": os.environ.get("RUNNER_OS"),
        "runner_arch": os.environ.get("RUNNER_ARCH"),
        "commit": os.environ.get("GITHUB_SHA"),
        "warmup_repetitions": 2,
        "measured_repetitions": 10,
        "measurements": measurements,
        "over_cap_correctness": {
            "requested_state_count": 20_001,
            "observed_state_count": hass.states.async_entity_ids_count(),
            "outcome": "record_limit",
            "enumeration_called": False,
        },
        "timing_thresholds_enforced": False,
    }
    version = os.environ.get("HA_CORE_VERSION", "unknown").replace(".", "_")
    Path(f"benchmark-results-{version}.json").write_text(
        json.dumps(result, indent=2) + "\n",
        encoding="utf-8",
    )

    for entity_id in owned_ids:
        hass.states.async_remove(entity_id)
