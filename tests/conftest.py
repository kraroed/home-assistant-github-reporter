"""Test fixtures scoped to this integration's needs."""

import pytest


@pytest.fixture(autouse=True, scope="session")
def mock_bluetooth_adapters():
    """Override the unrelated plugin Bluetooth fixture.

    This integration has no Bluetooth dependency. The upstream test plugin's
    autouse fixture currently patches a removed habluetooth.util attribute,
    preventing all tests from collecting. Keep Bluetooth setup out of this
    integration's test environment rather than adding a production dependency.
    """
    yield
