"""Charge-limit service validation must never silently discard partial input."""

from typing import Any
from unittest.mock import AsyncMock, MagicMock

from homeassistant.core import HomeAssistant
import pytest
import voluptuous as vol

from custom_components.kia_uvo import services
from custom_components.kia_uvo.const import DOMAIN


@pytest.mark.parametrize(
    "data",
    [{}, {"ac_limit": 80}, {"dc_limit": 90}, {"ac_limit": None, "dc_limit": 90}],
)
async def test_charge_limits_require_both_values(
    monkeypatch: pytest.MonkeyPatch, data: dict[str, Any]
) -> None:
    coordinator = MagicMock()
    coordinator.async_set_charge_limits = AsyncMock()
    monkeypatch.setattr(
        services, "_get_coordinator_from_device", lambda *_: coordinator
    )
    monkeypatch.setattr(services, "_get_vehicle_id_from_device", lambda *_: "vehicle-1")
    hass = HomeAssistant(".")
    services.async_setup_services(hass)

    with pytest.raises(vol.Invalid):
        await hass.services.async_call(
            DOMAIN, services.SERVICE_SET_CHARGE_LIMIT, data, blocking=True
        )
    coordinator.async_set_charge_limits.assert_not_awaited()


@pytest.mark.parametrize(
    "data", [{"ac_limit": 80, "dc_limit": 90}, {"ac_limit": "80", "dc_limit": "90"}]
)
async def test_charge_limits_preserve_complete_requests(
    monkeypatch: pytest.MonkeyPatch, data: dict[str, Any]
) -> None:
    coordinator = MagicMock()
    coordinator.async_set_charge_limits = AsyncMock()
    monkeypatch.setattr(
        services, "_get_coordinator_from_device", lambda *_: coordinator
    )
    monkeypatch.setattr(services, "_get_vehicle_id_from_device", lambda *_: "vehicle-1")
    hass = HomeAssistant(".")
    services.async_setup_services(hass)

    await hass.services.async_call(
        DOMAIN, services.SERVICE_SET_CHARGE_LIMIT, data, blocking=True
    )
    coordinator.async_set_charge_limits.assert_awaited_once_with("vehicle-1", 80, 90)
