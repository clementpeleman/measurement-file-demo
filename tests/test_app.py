"""Checks on the behaviour of the demo tool.

There are two test seams, agreed in the spec:
- the app as a user uses it (through Streamlit AppTest);
- the sample data: the same seed always gives the same file.
Internal functions of the analysis are not tested separately.
"""

import hashlib
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from measurements.sample_data import valid_measurement_file

APP = str(Path(__file__).resolve().parents[1] / "app.py")

THREE_READINGS = (
    b"timestamp,temperature,pressure\n"
    b"2026-01-01T00:00,20.0,1000\n"
    b"2026-01-01T01:00,22.0,1010\n"
    b"2026-01-01T02:00,24.0,1020\n"
)

# Fingerprint of valid_measurement_file(seed=7). If it changes, every session
# gets different sample data: only update it deliberately.
FINGERPRINT_SEED_7 = "0abe0a9e931c28d1dda8565657bdff1af05fc3b2b4e0cfc068cddc1641c75418"


def open_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    return at


def upload(at: AppTest, content: bytes) -> AppTest:
    at.file_uploader[0].upload("readings.csv", content, "text/csv").run()
    assert not at.exception, f"The app raised a technical error: {at.exception}"
    return at


def shown_summary(at: AppTest) -> pd.DataFrame:
    assert at.dataframe, "The page shows no summary."
    return at.dataframe[0].value


def test_valid_file_shows_summary_per_measurement():
    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert summary.loc["temperature"].to_dict() == {
        "Count": 3,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Mean": 22.0,
    }
    assert summary.loc["pressure"].to_dict() == {
        "Count": 3,
        "Minimum": 1000.0,
        "Maximum": 1020.0,
        "Mean": 1010.0,
    }


def test_generated_file_is_identical_for_the_same_seed():
    content = valid_measurement_file(seed=7)

    assert hashlib.sha256(content).hexdigest() == FINGERPRINT_SEED_7, (
        "The sample data for seed 7 has changed."
    )
    assert content != valid_measurement_file(seed=8)


def test_generated_file_shows_summary_for_every_measurement():
    summary = shown_summary(upload(open_app(), valid_measurement_file(seed=7, rows=24)))

    assert list(summary.index) == ["temperature", "pressure", "humidity"]
    assert (summary["Count"] == 24).all()
