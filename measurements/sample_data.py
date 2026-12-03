"""Reproducible sample measurement files, generated from a fixed seed.

Command line usage:

    uv run python -m measurements.sample_data <folder>
"""

import math
import random
import sys
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

from measurements.analysis import TIMESTAMP_COLUMN

START = datetime(2026, 1, 1)
DEFAULT_SEED = 42
DEFAULT_ROWS = 48

Table = list[list[str]]


def valid_measurement_file(seed: int = DEFAULT_SEED, rows: int = DEFAULT_ROWS) -> bytes:
    """A valid measurement file: one reading per hour of temperature, pressure and humidity."""
    return _render(_readings(seed, rows))


def missing_values_file(seed: int = DEFAULT_SEED, rows: int = DEFAULT_ROWS) -> bytes:
    """The valid file with about one in ten readings left empty, in every measurement."""
    table = _readings(seed, rows)
    rng = random.Random(f"missing values {seed}")
    for column in range(1, len(table[0])):
        for row in rng.sample(range(1, rows + 1), k=max(1, rows // 10)):
            table[row][column] = ""
    return _render(table)


def broken_file(seed: int = DEFAULT_SEED, rows: int = DEFAULT_ROWS) -> bytes:
    """The valid file without its timestamp column."""
    return _render([row[1:] for row in _readings(seed, rows)])


def semicolon_file(seed: int = DEFAULT_SEED, rows: int = DEFAULT_ROWS) -> bytes:
    """The valid file with semicolons between columns and decimal commas.

    The demo tool deliberately does not support this variant yet.
    """
    table = [[cell.replace(".", ",") for cell in row] for row in _readings(seed, rows)]
    return _render(table, separator=";")


SAMPLES: dict[str, Callable[..., bytes]] = {
    "valid.csv": valid_measurement_file,
    "missing-values.csv": missing_values_file,
    "broken.csv": broken_file,
    "semicolon.csv": semicolon_file,
}
"""Every sample file by its file name. Each generator takes an optional seed."""


def write_samples(folder: Path, seed: int = DEFAULT_SEED) -> list[Path]:
    """Write the sample files to a folder and return their paths."""
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, generate in SAMPLES.items():
        path = folder / name
        path.write_bytes(generate(seed))
        paths.append(path)
    return paths


def _readings(seed: int, rows: int) -> Table:
    """The header and one row per hour, as text cells."""
    rng = random.Random(seed)
    table = [[TIMESTAMP_COLUMN, "temperature", "pressure", "humidity"]]
    for hour in range(rows):
        timestamp = (START + timedelta(hours=hour)).strftime("%Y-%m-%dT%H:%M")
        daily_cycle = math.sin(2 * math.pi * hour / 24)
        temperature = 20 + 3 * daily_cycle + rng.gauss(0, 0.5)
        pressure = 1013 + rng.gauss(0, 2)
        humidity = 50 - 8 * daily_cycle + rng.gauss(0, 2)
        table.append(
            [timestamp, f"{temperature:.1f}", f"{pressure:.1f}", f"{humidity:.1f}"]
        )
    return table


def _render(table: Table, separator: str = ",") -> bytes:
    return ("".join(separator.join(row) + "\n" for row in table)).encode("utf-8")


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "samples")
    for path in write_samples(target):
        print(path)
