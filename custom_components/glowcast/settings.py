"""The user's settings in the entry's options (architecture section 5).

The only place that reads `Settings` from `options` or writes them back.
"""

import logging
from collections.abc import Mapping
from typing import Any

from .const import (
    CONF_ADAPTIVE_BRIGHTNESS,
    CONF_BRIGHTNESS,
    CONF_BRIGHTNESS_MODE,
    CONF_INTENSITY,
    CONF_LIVELINESS,
    CONF_MINIMUM_BRIGHTNESS,
    CONF_UPDATE_RATE,
    DEFAULT_ADAPTIVE_BRIGHTNESS,
    DEFAULT_BRIGHTNESS,
    DEFAULT_INTENSITY,
    DEFAULT_LIVELINESS,
    DEFAULT_MINIMUM_BRIGHTNESS,
    DEFAULT_UPDATE_RATE,
)
from .core.liveliness import Liveliness
from .core.pipeline import Settings, UpdateRate

_LOGGER = logging.getLogger(__name__)

# Unknown update rates and levels already logged; the settings are read at
# every start.
_warned: set[str] = set()


def read_settings(options: Mapping[str, Any]) -> Settings:
    """Read the settings; a missing key (an older entry) gets its default."""
    mode = options.get(CONF_BRIGHTNESS_MODE)
    adaptive = options.get(
        CONF_ADAPTIVE_BRIGHTNESS, DEFAULT_ADAPTIVE_BRIGHTNESS
    ) is not False
    if mode in ("adaptive", "fixed"):
        adaptive = mode == "adaptive"
    return Settings(
        # Number selectors return floats.
        brightness=int(options.get(CONF_BRIGHTNESS, DEFAULT_BRIGHTNESS)),
        intensity=int(options.get(CONF_INTENSITY, DEFAULT_INTENSITY)),
        update_rate=_update_rate(options.get(CONF_UPDATE_RATE, DEFAULT_UPDATE_RATE)),
        liveliness=_liveliness(options.get(CONF_LIVELINESS, DEFAULT_LIVELINESS)),
        adaptive_brightness=adaptive,
        color_only=mode == "color_only",
        minimum_brightness=_minimum_brightness(
            options.get(CONF_MINIMUM_BRIGHTNESS, DEFAULT_MINIMUM_BRIGHTNESS)
        ),
    )


def write_settings(settings: Settings) -> dict[str, Any]:
    """The settings as they are stored in `options`."""
    result: dict[str, Any] = {
        CONF_BRIGHTNESS: settings.brightness,
        CONF_INTENSITY: settings.intensity,
        CONF_UPDATE_RATE: settings.update_rate.value,
        CONF_LIVELINESS: settings.liveliness.value,
    }
    # Missing new keys mean the historical behaviour (also on downgrade).
    if not settings.adaptive_brightness:
        result[CONF_ADAPTIVE_BRIGHTNESS] = False
    if settings.color_only:
        result[CONF_BRIGHTNESS_MODE] = "color_only"
    if settings.minimum_brightness != DEFAULT_MINIMUM_BRIGHTNESS:
        result[CONF_MINIMUM_BRIGHTNESS] = settings.minimum_brightness
    return result


def merge_settings(options: Mapping[str, Any], settings: Settings) -> dict[str, Any]:
    """Preserve unrelated options and remove new keys reset to their defaults."""
    result = dict(options)
    result.pop(CONF_ADAPTIVE_BRIGHTNESS, None)
    result.pop(CONF_BRIGHTNESS_MODE, None)
    result.pop(CONF_MINIMUM_BRIGHTNESS, None)
    result.update(write_settings(settings))
    return result


def _minimum_brightness(value: Any) -> int:
    """Read the percentage, falling back safely for invalid stored values."""
    try:
        return max(0, min(100, int(value)))
    except (TypeError, ValueError, OverflowError):
        return DEFAULT_MINIMUM_BRIGHTNESS


def _update_rate(value: Any) -> UpdateRate:
    """The stored rate; an unknown one (renamed or removed later) gets the default."""
    try:
        return UpdateRate(value)
    except ValueError:
        if str(value) not in _warned:
            _warned.add(str(value))
            _LOGGER.warning(
                "Unknown update rate %r in Glowcast's settings; using %s",
                value,
                DEFAULT_UPDATE_RATE,
            )
        return UpdateRate(DEFAULT_UPDATE_RATE)


def _liveliness(value: Any) -> Liveliness:
    """The stored level; an unknown one (renamed or removed later) gets the
    default."""
    try:
        return Liveliness(value)
    except ValueError:
        if f"liveliness {value}" not in _warned:
            _warned.add(f"liveliness {value}")
            _LOGGER.warning(
                "Unknown liveliness %r in Glowcast's settings; using %s",
                value,
                DEFAULT_LIVELINESS,
            )
        return Liveliness(DEFAULT_LIVELINESS)
