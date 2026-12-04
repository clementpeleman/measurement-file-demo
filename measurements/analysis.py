"""Analyse a measurement file: from raw bytes to a summary per measurement."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from io import BytesIO

import pandas as pd

TIMESTAMP_COLUMN = "timestamp"


class MeasurementFileError(Exception):
    """The file is not a measurement file this tool can read.

    The message is written in plain language for the user: it says what is
    wrong and, where possible, how to fix it.
    """


@dataclass(frozen=True)
class Analysis:
    """The analysis of a valid measurement file.

    `summary` has one row per measurement and the columns
    Count, Missing, Minimum, Maximum and Mean. Missing values are left
    out of Count, Minimum, Maximum and Mean, never read as zero.

    `series` has one column per measurement, indexed by the time of each
    reading: the data for a chart over time.
    """

    summary: pd.DataFrame
    series: pd.DataFrame

    def count_above(self, thresholds: Mapping[str, float]) -> pd.Series:
        """Per measurement, how many readings are above its threshold.

        Empty for a measurement without a threshold. Missing readings are
        never counted as above.
        """
        return pd.Series(
            {
                measurement: (self.series[measurement] > thresholds[measurement]).sum()
                if measurement in thresholds
                else None
                for measurement in self.series.columns
            },
            dtype="Int64",
        )


def analyse(content: bytes) -> Analysis:
    """Analyse a measurement file: a CSV with a timestamp column and measurement columns.

    Raises MeasurementFileError with a plain-language message when the file
    cannot be analysed.
    """
    if _uses_semicolons(content):
        raise MeasurementFileError(
            "This file uses semicolons to separate its columns. "
            "That format is not supported yet. Save the file with commas "
            "between the columns and a decimal point (20.5, not 20,5)."
        )

    readings = _read_csv(content)
    if TIMESTAMP_COLUMN not in readings.columns:
        raise MeasurementFileError(
            f"The file has no '{TIMESTAMP_COLUMN}' column. "
            f"A measurement file needs a column called '{TIMESTAMP_COLUMN}' "
            "with the time of each reading."
        )
    # Spreadsheet programs often end an export with rows of empty cells.
    readings = readings.dropna(subset=[TIMESTAMP_COLUMN])
    timestamp_column = readings.pop(TIMESTAMP_COLUMN)
    measurements = readings
    if measurements.columns.empty:
        raise MeasurementFileError(
            "The file has no measurement columns. Next to the "
            f"'{TIMESTAMP_COLUMN}' column, add one column per measurement."
        )
    if measurements.empty:
        raise MeasurementFileError(
            "The file has a header row but no readings below it."
        )

    timestamps = _read_timestamps(timestamp_column)

    for column in measurements.columns:
        if not pd.api.types.is_numeric_dtype(measurements[column]):
            raise MeasurementFileError(
                f"The column '{column}' contains text where numbers are expected. "
                "Every measurement column may only contain numbers or empty cells."
            )

    summary = pd.DataFrame(
        {
            "Count": measurements.count(),
            "Missing": measurements.isna().sum(),
            "Minimum": measurements.min(),
            "Maximum": measurements.max(),
            "Mean": measurements.mean(),
        }
    )
    summary.index.name = "Measurement"

    series = measurements.set_index(timestamps)
    return Analysis(summary=summary, series=series)


def _read_csv(content: bytes) -> pd.DataFrame:
    """Read the CSV, turning the reader's technical errors into plain language."""
    try:
        return pd.read_csv(BytesIO(content))
    except pd.errors.EmptyDataError:
        raise MeasurementFileError(
            "The file is empty. Choose a measurement file with a header row and readings."
        ) from None
    except UnicodeDecodeError:
        raise MeasurementFileError(
            "The file could not be read because it is not saved as UTF-8 text. "
            "Save it again as 'CSV UTF-8' and upload it once more."
        ) from None
    except pd.errors.ParserError as error:
        # pandas reports a row with too many values as
        # "Expected 2 fields in line 3, saw 3"; other parser errors differ.
        too_many = re.search(r"Expected \d+ fields in line (\d+)", str(error))
        if too_many:
            raise MeasurementFileError(
                f"Line {too_many.group(1)} of the file has more values than the "
                "header has columns. Check that every row has one value per column."
            ) from None
        raise MeasurementFileError(
            "The file could not be read as a table of comma-separated values. "
            "Check that it is a CSV file and that every quote mark is closed."
        ) from None


def _uses_semicolons(content: bytes) -> bool:
    """Whether the header row separates its columns with semicolons instead of commas."""
    header = content.split(b"\n", 1)[0]
    fields = [field.strip() for field in header.split(b";")]
    return len(fields) > 1 and (
        TIMESTAMP_COLUMN.encode() in fields or header.count(b";") > header.count(b",")
    )


def _read_timestamps(column: pd.Series) -> pd.Series:
    """Read the timestamp column as dates and times, or explain which one is wrong."""
    try:
        timestamps = pd.to_datetime(column, format="ISO8601", errors="coerce")
    except ValueError:
        # pandas refuses a column that mixes time zones, even with errors="coerce".
        raise MeasurementFileError(
            "The timestamps could not be read as dates and times. Check that "
            "every timestamp uses the same time zone, like 2026-01-01T13:00."
        ) from None

    unreadable = timestamps.isna().to_numpy()
    if unreadable.any():
        position = int(unreadable.argmax())
        value = column.iloc[position]
        if pd.isna(value) or not str(value).strip():
            raise MeasurementFileError(
                f"Reading {position + 1} has no timestamp. "
                "Give every reading a date and time, like 2026-01-01T13:00."
            )
        raise MeasurementFileError(
            f"The timestamp '{value}' of reading {position + 1} is not a date and "
            "time. Write each timestamp like 2026-01-01T13:00."
        )
    return timestamps
