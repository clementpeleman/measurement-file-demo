"""The tool's settings, read from settings.toml in the project folder."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

SETTINGS_FILE = Path(__file__).resolve().parents[1] / "settings.toml"
SECTIONS = ("units", "thresholds")


class SettingsError(Exception):
    """The settings file has a mistake. The message says, in plain language, where."""


@dataclass(frozen=True)
class Settings:
    """`units` maps a measurement to the unit shown next to it, and
    `thresholds` maps a measurement to its standard threshold."""

    units: dict[str, str]
    thresholds: dict[str, float]


def load_settings() -> Settings:
    """Read the settings file. It is read again on every run of the page.

    Raises SettingsError with a plain-language message when the file has a mistake.
    """
    try:
        with SETTINGS_FILE.open("rb") as file:
            values = tomllib.load(file)
    except tomllib.TOMLDecodeError as error:
        line = re.search(r"at line (\d+)", str(error))
        where = f"on line {line.group(1)}" if line else "somewhere"
        raise SettingsError(
            f"The settings file settings.toml has a mistake {where}. "
            'Put text between quotes ("°C") and write numbers without quotes (22.5).'
        ) from None

    for section, content in values.items():
        if section not in SECTIONS:
            raise SettingsError(
                f"The settings file settings.toml has an unknown part '{section}'. "
                "It only knows [units] and [thresholds]: check the spelling."
            )
        if not isinstance(content, dict):
            raise SettingsError(
                f"In the settings file settings.toml, '{section}' should be a "
                f"section: a line [{section}] with one setting per line below it."
            )

    thresholds = {}
    for measurement, value in values.get("thresholds", {}).items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise SettingsError(
                f"In the settings file settings.toml, the threshold of {measurement} "
                f"is not a number: {value!r}. Write it without quotes, like 22.5."
            )
        thresholds[measurement] = float(value)

    units = {
        measurement: str(unit) for measurement, unit in values.get("units", {}).items()
    }
    return Settings(units=units, thresholds=thresholds)
