"""Reproducible sample measurement files, generated from a fixed seed.

Command line usage:

    uv run python -m measurements.sample_data <folder>
"""

import math
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

from measurements.analysis import TIMESTAMP_COLUMN

START = datetime(2026, 1, 1)
DEFAULT_SEED = 42


def valid_measurement_file(seed: int = DEFAULT_SEED, rows: int = 48) -> bytes:
    """A valid measurement file: one reading per hour of temperature, pressure and humidity."""
    rng = random.Random(seed)
    lines = [f"{TIMESTAMP_COLUMN},temperature,pressure,humidity"]
    for hour in range(rows):
        timestamp = (START + timedelta(hours=hour)).strftime("%Y-%m-%dT%H:%M")
        daily_cycle = math.sin(2 * math.pi * hour / 24)
        temperature = 20 + 3 * daily_cycle + rng.gauss(0, 0.5)
        pressure = 1013 + rng.gauss(0, 2)
        humidity = 50 - 8 * daily_cycle + rng.gauss(0, 2)
        lines.append(f"{timestamp},{temperature:.1f},{pressure:.1f},{humidity:.1f}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def write_samples(folder: Path, seed: int = DEFAULT_SEED) -> list[Path]:
    """Write the sample files to a folder and return their paths."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "valid.csv"
    path.write_bytes(valid_measurement_file(seed))
    return [path]


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "samples")
    for path in write_samples(target):
        print(path)
