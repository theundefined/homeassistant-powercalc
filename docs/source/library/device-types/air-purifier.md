# Air purifier

Air purifiers are represented by a Home Assistant `fan` entity.

Use the linear calculation strategy when power consumption follows the configured fan percentage.

## JSON

```json
{
  "calculation_strategy": "linear",
  "device_type": "air_purifier",
  "linear_config": {
    "calibrate": [
      "0 -> 2.0",
      "50 -> 12.0",
      "100 -> 35.0"
    ]
  },
  "standby_power": 0.5
}
```

!!! note
    Required fields are omitted in this example for brevity. For the full list of required fields see the
    [model structure](../structure.md).

## Purifiers without a fan percentage

Some integrations expose only preset modes on the `fan` entity, without a `percentage` attribute. When the
integration provides a related motor speed sensor, use a composite strategy whose entry sets `entity_id` to that
sensor and calibrate the linear strategy in its unit, such as rpm. See
[Using a different source entity](../../strategies/composite.md#using-a-different-source-entity).

```json
{
  "calculation_strategy": "composite",
  "compatible_integrations": [
    "xiaomi_miio"
  ],
  "composite_config": {
    "mode": "stop_at_first",
    "strategies": [
      {
        "entity_id": "[[entity_by_translation_key:motor2_speed]]",
        "linear": {
          "calibrate": [
            "0 -> 2.0",
            "1145 -> 11.45",
            "2195 -> 63.0"
          ]
        }
      }
    ]
  },
  "device_type": "air_purifier",
  "min_version": "v1.25.5",
  "standby_power": 1.21
}
```

The motor speed follows the device in every preset, including automatic modes, so one calibration covers them.
The power sensor becomes unavailable while the speed sensor has no value. `standby_power` still applies when the
`fan` entity is off.
