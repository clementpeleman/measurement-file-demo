"""Analyse a measurement file: from raw bytes to a summary per measurement."""

from dataclasses import dataclass
from io import BytesIO

import pandas as pd

TIMESTAMP_COLUMN = "timestamp"


@dataclass(frozen=True)
class Analysis:
    """The analysis of a valid measurement file.

    `summary` has one row per measurement and the columns
    Count, Minimum, Maximum and Mean.
    """

    summary: pd.DataFrame


def analyse(content: bytes) -> Analysis:
    """Analyse a measurement file: a CSV with a timestamp column and measurement columns."""
    readings = pd.read_csv(BytesIO(content), parse_dates=[TIMESTAMP_COLUMN])
    measurements = readings.drop(columns=TIMESTAMP_COLUMN)

    summary = pd.DataFrame(
        {
            "Count": measurements.count(),
            "Minimum": measurements.min(),
            "Maximum": measurements.max(),
            "Mean": measurements.mean(),
        }
    )
    summary.index.name = "Measurement"
    return Analysis(summary=summary)
