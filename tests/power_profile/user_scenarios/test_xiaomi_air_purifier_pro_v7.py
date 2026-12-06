from homeassistant.const import CONF_ENTITY_ID, STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from custom_components.powercalc.const import CONF_CUSTOM_MODEL_DIRECTORY
from custom_components.powercalc.helpers import get_library_path
from tests.common import (
    assert_entity_state,
    mock_devices,
    mock_entities_in_registry,
    run_powercalc_setup,
    set_states,
)

FAN_ENTITY = "fan.air_purifier"
MOTOR2_SPEED_ENTITY = "sensor.air_purifier_second_motor_speed"
POWER_ENTITY = "sensor.air_purifier_power"


async def test_power_follows_second_motor_speed(hass: HomeAssistant) -> None:
    """
    The xiaomi_miio fan entity of zhimi.airpurifier.v7 has no percentage attribute.
    The profile follows the related second motor speed sensor (rpm) instead.
    """
    mock_devices(hass, {"purifier": {"manufacturer": "Xiaomi", "model": "zhimi.airpurifier.v7"}})
    mock_entities_in_registry(
        hass,
        {
            FAN_ENTITY: {"platform": "xiaomi_miio", "device_id": "purifier"},
            MOTOR2_SPEED_ENTITY: {
                "platform": "xiaomi_miio",
                "device_id": "purifier",
                "translation_key": "motor2_speed",
            },
        },
    )
    await set_states(hass, [(FAN_ENTITY, STATE_ON, {"preset_mode": "Favorite"}), (MOTOR2_SPEED_ENTITY, "0")])

    await run_powercalc_setup(
        hass,
        {
            CONF_ENTITY_ID: FAN_ENTITY,
            CONF_CUSTOM_MODEL_DIRECTORY: get_library_path("xiaomi/zhimi.airpurifier.v7"),
        },
    )

    assert_entity_state(hass, POWER_ENTITY, "2.00")

    # Silent preset and favorite level 1 both run the second motor at 645 rpm
    await set_states(hass, [(FAN_ENTITY, STATE_ON, {"preset_mode": "Silent"}), (MOTOR2_SPEED_ENTITY, "645")])
    assert_entity_state(hass, POWER_ENTITY, "4.45")

    # Changing only the rpm, as in Auto mode, updates the power
    await set_states(hass, [(FAN_ENTITY, STATE_ON, {"preset_mode": "Auto"}), (MOTOR2_SPEED_ENTITY, "1393")])
    assert_entity_state(hass, POWER_ENTITY, "18.36")

    # Between 1393 rpm (18.36 W) and 1496 rpm (22.0 W)
    await set_states(hass, [(MOTOR2_SPEED_ENTITY, "1444")])
    assert_entity_state(hass, POWER_ENTITY, "20.16")

    await set_states(hass, [(MOTOR2_SPEED_ENTITY, "2195")])
    assert_entity_state(hass, POWER_ENTITY, "63.00")

    await set_states(hass, [(FAN_ENTITY, STATE_OFF)])
    assert_entity_state(hass, POWER_ENTITY, "1.21")


async def test_power_unavailable_without_second_motor_speed(hass: HomeAssistant) -> None:
    """Without an rpm reading the profile cannot estimate the motor power."""
    mock_devices(hass, {"purifier": {"manufacturer": "Xiaomi", "model": "zhimi.airpurifier.v7"}})
    mock_entities_in_registry(
        hass,
        {
            FAN_ENTITY: {"platform": "xiaomi_miio", "device_id": "purifier"},
            MOTOR2_SPEED_ENTITY: {
                "platform": "xiaomi_miio",
                "device_id": "purifier",
                "translation_key": "motor2_speed",
            },
        },
    )
    await set_states(hass, [(FAN_ENTITY, STATE_ON), (MOTOR2_SPEED_ENTITY, STATE_UNAVAILABLE)])

    await run_powercalc_setup(
        hass,
        {
            CONF_ENTITY_ID: FAN_ENTITY,
            CONF_CUSTOM_MODEL_DIRECTORY: get_library_path("xiaomi/zhimi.airpurifier.v7"),
        },
    )

    assert_entity_state(hass, POWER_ENTITY, STATE_UNAVAILABLE)
