"""Checks on the behaviour of the demo tool.

There are two test seams, agreed in the spec:
- the app as a user uses it (through Streamlit AppTest);
- the sample data: the same seed always gives the same file.
Internal functions of the analysis are not tested separately.
"""

import hashlib
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from measurements.sample_data import (
    SAMPLES,
    broken_file,
    missing_values_file,
    semicolon_file,
    valid_measurement_file,
)

APP = str(Path(__file__).resolve().parents[1] / "app.py")

THREE_READINGS = (
    b"timestamp,temperature,pressure\n"
    b"2026-01-01T00:00,20.0,1000\n"
    b"2026-01-01T01:00,22.0,1010\n"
    b"2026-01-01T02:00,24.0,1020\n"
)

# Fingerprints of every sample file for seed 7. If one changes, every session
# gets different sample data: only update them deliberately.
FINGERPRINTS_SEED_7 = {
    valid_measurement_file: "0abe0a9e931c28d1dda8565657bdff1af05fc3b2b4e0cfc068cddc1641c75418",
    missing_values_file: "9734b63ec5e6622f006653efe18ef6cfbffb29c7a79abd464ce02689a540cb2c",
    broken_file: "ee7a5ed5baa260c38b08f3bffdbb5611bbfdaefe150ed69576b7668ceda1267c",
    semicolon_file: "6c2dd261438a34d1fd035eb410fa75ab4944ed43c07327bf0c63ac2732c08c4b",
}


def open_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    return at


def upload(at: AppTest, content: bytes) -> AppTest:
    at.file_uploader[0].upload("readings.csv", content, "text/csv").run()
    assert_no_technical_error(at)
    return at


def choose_sample(at: AppTest, name: str) -> AppTest:
    at.selectbox[0].select(name).run()
    assert_no_technical_error(at)
    return at


def assert_no_technical_error(at: AppTest) -> None:
    assert not at.exception, f"The app raised a technical error: {at.exception}"


def shown_summary(at: AppTest) -> pd.DataFrame:
    assert at.dataframe, "The page shows no summary."
    return at.dataframe[0].value


def shows_chart(at: AppTest) -> bool:
    # st.line_chart renders as a Vega-Lite chart; AppTest has no named accessor for it.
    return bool(at.get("vega_lite_chart"))


def shown_error(at: AppTest) -> str:
    assert at.error, "The page shows no error message."
    assert not at.dataframe, "The page shows a summary next to the error message."
    assert not shows_chart(at), "The page shows a chart next to the error message."
    return at.error[0].value


def what_the_page_shows(at: AppTest) -> dict:
    """The summary, error messages and chart on the page, to compare two pages."""
    return {
        "summary": at.dataframe[0].value.to_dict() if at.dataframe else None,
        "errors": [error.value for error in at.error],
        "chart": shows_chart(at),
    }


def test_valid_file_shows_summary_per_measurement():
    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert summary.loc["temperature"].to_dict() == {
        "Count": 3,
        "Missing": 0,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Mean": 22.0,
    }, "The summary for temperature is wrong."
    assert summary.loc["pressure"].to_dict() == {
        "Count": 3,
        "Missing": 0,
        "Minimum": 1000.0,
        "Maximum": 1020.0,
        "Mean": 1010.0,
    }, "The summary for pressure is wrong."


def test_valid_file_shows_a_chart_over_time():
    at = upload(open_app(), THREE_READINGS)

    assert shows_chart(at), "The page shows no chart of the measurements over time."


def test_missing_values_count_as_missing_not_as_zero():
    summary = shown_summary(
        upload(
            open_app(),
            b"timestamp,temperature,pressure\n"
            b"2026-01-01T00:00,20.0,1000\n"
            b"2026-01-01T01:00,,1010\n"
            b"2026-01-01T02:00,24.0,\n"
            b"2026-01-01T03:00,,1020\n",
        )
    )

    assert summary.loc["temperature"].to_dict() == {
        "Count": 2,
        "Missing": 2,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Mean": 22.0,
    }, "Missing temperature values are not counted as missing."
    assert summary.loc["pressure", "Missing"] == 1, (
        "The number of missing pressure values is not shown."
    )


def test_file_without_timestamp_column_names_the_missing_column():
    message = shown_error(
        upload(
            open_app(),
            b"time,temperature\n2026-01-01T00:00,20.0\n",
        )
    )

    assert "timestamp" in message, (
        f"The error message does not name the missing column: {message!r}"
    )


def test_text_in_a_measurement_column_names_the_column():
    message = shown_error(
        upload(
            open_app(),
            b"timestamp,temperature,pressure\n"
            b"2026-01-01T00:00,20.0,1000\n"
            b"2026-01-01T01:00,20.5,high\n",
        )
    )

    assert "pressure" in message, (
        f"The error message does not name the column with text instead of numbers: {message!r}"
    )


@pytest.mark.parametrize(
    ("content", "what_is_wrong"),
    [
        pytest.param(b"", "empty", id="empty file"),
        pytest.param(
            b"timestamp,temperature\n2026-01-01T00:00,20.0\n2026-01-01T01:00,20.5,7\n",
            "more values",
            id="row with more values than columns",
        ),
        pytest.param(
            "timestamp,température\n2026-01-01T00:00,20.0\n".encode("latin-1"),
            "UTF-8",
            id="file not saved as UTF-8",
        ),
        pytest.param(
            b'timestamp,temperature\n2026-01-01T00:00,"20.0\n',
            "could not be read",
            id="unclosed quote",
        ),
        pytest.param(
            b"timestamp,temperature\n", "no readings", id="header without readings"
        ),
        pytest.param(
            b"timestamp,temperature\n2026-01-01T00:00,20.0\nyesterday,21.0\n",
            "'yesterday'",
            id="timestamp that is not a date and time",
        ),
        pytest.param(
            b"timestamp,temperature\n2026-01-01T00:00,20.0\n\n\nlater,21.0\n",
            "'later'",
            id="unreadable timestamp after blank lines",
        ),
        pytest.param(
            b"timestamp,temperature\n2026-01-01T00:00,20.0\n,21.0\n",
            "Reading 2",
            id="reading without a timestamp",
        ),
        pytest.param(
            b"timestamp,temperature\n"
            b"2026-01-01T00:00+01:00,20.0\n"
            b"2026-01-01T01:00Z,21.0\n",
            "time zone",
            id="timestamps in different time zones",
        ),
        pytest.param(
            b"timestamp\n2026-01-01T00:00\n",
            "no measurement columns",
            id="timestamp without measurements",
        ),
        pytest.param(
            b"timestamp;temperature,C\n2026-01-01T00:00;20,5\n",
            "not supported",
            id="semicolon file with a comma in its header",
        ),
    ],
)
def test_unreadable_file_says_what_is_wrong(content: bytes, what_is_wrong: str):
    message = shown_error(upload(open_app(), content))

    assert what_is_wrong in message, (
        f"The error message does not say what is wrong ({what_is_wrong!r}): {message!r}"
    )


def test_semicolon_file_explains_the_format_is_not_supported():
    message = shown_error(
        upload(
            open_app(),
            b"timestamp;temperature;pressure\n"
            b"2026-01-01T00:00;20,5;1013,2\n"
            b"2026-01-01T01:00;21,0;1012,8\n",
        )
    )

    assert "semicolon" in message and "not supported" in message, (
        f"The error message does not explain that semicolon files are not supported: {message!r}"
    )


@pytest.mark.parametrize(
    "generate", FINGERPRINTS_SEED_7, ids=lambda generate: generate.__name__
)
def test_generated_file_is_identical_for_the_same_seed(generate):
    content = generate(seed=7)

    assert hashlib.sha256(content).hexdigest() == FINGERPRINTS_SEED_7[generate], (
        f"The sample data from {generate.__name__} for seed 7 has changed."
    )
    assert content != generate(seed=8), f"{generate.__name__} ignores the seed."


def test_generated_file_shows_summary_for_every_measurement():
    summary = shown_summary(upload(open_app(), valid_measurement_file(seed=7, rows=24)))

    assert list(summary.index) == ["temperature", "pressure", "humidity"], (
        "The summary does not show every measurement of the generated file."
    )
    assert all(summary["Count"] == 24), "The summary does not count every reading."


def test_generated_file_with_missing_values_shows_them_as_missing():
    summary = shown_summary(upload(open_app(), missing_values_file(seed=7, rows=24)))

    assert all(summary["Missing"] > 0), (
        "The generated file with missing values shows no missing values for some measurement."
    )
    assert all(summary["Count"] + summary["Missing"] == 24), (
        "Count and Missing together do not add up to the number of readings."
    )


def test_generated_broken_file_names_the_missing_column():
    message = shown_error(upload(open_app(), broken_file(seed=7)))

    assert "timestamp" in message, (
        f"The error for the generated broken file does not name the missing column: {message!r}"
    )


def test_generated_semicolon_file_explains_the_format_is_not_supported():
    message = shown_error(upload(open_app(), semicolon_file(seed=7)))

    assert "not supported" in message, (
        f"The error for the generated semicolon file does not say the format is not supported: {message!r}"
    )


@pytest.mark.parametrize("name", SAMPLES)
def test_choosing_a_sample_file_shows_the_same_as_uploading_it(name: str):
    chosen = what_the_page_shows(choose_sample(open_app(), name))

    uploaded = what_the_page_shows(upload(open_app(), SAMPLES[name]()))

    assert chosen["summary"] or chosen["errors"], (
        f"Choosing the sample file {name} shows neither a summary nor an error."
    )
    assert chosen == uploaded, (
        f"Choosing the sample file {name} shows something different from uploading it."
    )


def test_an_uploaded_file_takes_the_place_of_a_chosen_sample():
    at = upload(choose_sample(open_app(), "broken.csv"), THREE_READINGS)

    assert not at.error, "The page still shows the chosen sample instead of the upload."
    assert list(shown_summary(at).index) == ["temperature", "pressure"], (
        "The page does not show the summary of the uploaded file."
    )
    assert any("readings.csv" in caption.value for caption in at.caption), (
        "The page does not say which file it shows."
    )
