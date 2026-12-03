"""Analyse a measurement file: from raw bytes to a summary per measurement."""

import re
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
    """

    summary: pd.DataFrame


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
    measurements = readings.drop(columns=TIMESTAMP_COLUMN)
    if measurements.columns.empty:
        raise MeasurementFileError(
            "The file has no measurement columns. Next to the "
            f"'{TIMESTAMP_COLUMN}' column, add one column per measurement."
        )
    if readings.empty:
        raise MeasurementFileError(
            "The file has a header row but no readings below it."
        )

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
    return Analysis(summary=summary)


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
