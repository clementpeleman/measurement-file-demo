"""Checks on the behaviour of the demo tool.

There are two test seams, agreed in the spec:
- the app as a user uses it (through Streamlit AppTest);
- the sample data: the same seed always gives the same file.
Internal functions of the analysis are not tested separately.

The checks find each part of the page by what it says, such as its label,
not by its position. The threshold table has no label, so the checks find it
by its key, which starts with "threshold table". A maker can then add a part to the page, such as a
filter, without breaking checks about other parts.

The checks use their own settings file (SETTINGS_FOR_CHECKS), so a maker can
change settings.toml without breaking them. One check makes sure the real
settings.toml can be read.
"""

import hashlib
from collections.abc import Iterable
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from measurements import settings
from measurements.sample_data import (
    SAMPLES,
    broken_file,
    missing_values_file,
    semicolon_file,
    valid_measurement_file,
)

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")
SETTINGS_FILE = ROOT / "settings.toml"

SETTINGS_FOR_CHECKS = """\
[units]
temperature = "°C"
pressure = "hPa"

[thresholds]
temperature = 22.0
pressure = 1015.0
"""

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


@pytest.fixture(autouse=True)
def settings_for_checks(tmp_path, monkeypatch) -> Path:
    """Point the app at the settings file of the checks."""
    path = tmp_path / "settings.toml"
    path.write_text(SETTINGS_FOR_CHECKS, encoding="utf-8")
    monkeypatch.setattr(settings, "SETTINGS_FILE", path)
    return path


@pytest.fixture
def change_setting(settings_for_checks: Path):
    """Change one line in the settings file of the checks."""

    def change(old_line: str, new_line: str) -> None:
        text = settings_for_checks.read_text(encoding="utf-8")
        assert old_line in text, (
            f"The settings of the checks have no line {old_line!r}."
        )
        settings_for_checks.write_text(
            text.replace(old_line, new_line), encoding="utf-8"
        )

    return change


def open_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    return at


def upload(at: AppTest, content: bytes) -> AppTest:
    at.file_uploader[0].upload("readings.csv", content, "text/csv").run()
    assert_no_technical_error(at)
    return at


def the_one[Part](found: list[Part], what: str) -> Part:
    """The only part of the page in `found`; `what` describes it in a failure message."""
    assert len(found) == 1, (
        f"The page should show exactly one {what}, but shows {len(found)}."
    )
    return found[0]


def by_label[Widget](widgets: Iterable[Widget], label: str, what: str) -> Widget:
    """The one widget whose label contains `label`."""
    return the_one(
        [widget for widget in widgets if label in widget.label],
        f"{what} labelled {label!r}",
    )


def choose_sample(at: AppTest, name: str) -> AppTest:
    by_label(at.selectbox, "sample file", "list of sample files").select(name).run()
    assert_no_technical_error(at)
    return at


def assert_no_technical_error(at: AppTest) -> None:
    assert not at.exception, f"The app raised a technical error: {at.exception}"


def summary_on_page(at: AppTest) -> pd.DataFrame | None:
    """The summary per measurement: the table with a Count column, if the page shows it."""
    tables = [table.value for table in at.dataframe if "Count" in table.value.columns]
    assert len(tables) <= 1, "The page shows more than one summary."
    return tables[0] if tables else None


def shown_summary(at: AppTest) -> pd.DataFrame:
    summary = summary_on_page(at)
    assert summary is not None, "The page shows no summary."
    return summary


def fill_in_table(at: AppTest, measurement: str, **cells) -> AppTest:
    """Change cells in the row of one measurement, without applying them yet."""
    table = the_one(
        [
            table
            for table in at.data_editor
            if table.key and table.key.startswith("threshold table")
        ],
        "table to fill in thresholds",
    )
    row = list(table.value.index).index(measurement)
    at.session_state[table.key] = {
        "edited_rows": {row: cells},
        "added_rows": [],
        "deleted_rows": [],
    }
    return at


def fill_in_threshold(
    at: AppTest, measurement: str, threshold: float, note: str = ""
) -> AppTest:
    """Type a threshold and a note in the table, without applying them yet."""
    return fill_in_table(at, measurement, Threshold=threshold, Note=note)


def apply_thresholds(at: AppTest) -> AppTest:
    by_label(at.form_submit_button, "Apply thresholds", "button").click().run()
    assert_no_technical_error(at)
    return at


def statistics(summary: pd.DataFrame, measurement: str) -> dict:
    """The counted and calculated values of one measurement in the summary."""
    return summary.loc[
        measurement, ["Count", "Missing", "Minimum", "Maximum", "Mean"]
    ].to_dict()


def shows_chart(at: AppTest) -> bool:
    # st.line_chart renders as a Vega-Lite chart; AppTest has no named accessor for it.
    return bool(at.get("vega_lite_chart"))


def shown_error(at: AppTest) -> str:
    assert at.error, "The page shows no error message."
    assert summary_on_page(at) is None, (
        "The page shows a summary next to the error message."
    )
    assert not shows_chart(at), "The page shows a chart next to the error message."
    return at.error[0].value


def what_the_page_shows(at: AppTest) -> dict:
    """The summary, error messages and chart on the page, to compare two pages."""
    summary = summary_on_page(at)
    return {
        # Empty cells become None, so two empty cells compare as equal.
        "summary": summary.astype(object).where(lambda v: v.notna(), None).to_dict()
        if summary is not None
        else None,
        "errors": [error.value for error in at.error],
        "chart": shows_chart(at),
    }


def test_valid_file_shows_summary_per_measurement():
    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert statistics(summary, "temperature") == {
        "Count": 3,
        "Missing": 0,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Mean": 22.0,
    }, "The summary for temperature is wrong."
    assert statistics(summary, "pressure") == {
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

    assert statistics(summary, "temperature") == {
        "Count": 2,
        "Missing": 2,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Mean": 22.0,
    }, "Missing temperature values are not counted as missing."
    assert summary.loc["pressure", "Missing"] == 1, (
        "The number of missing pressure values is not shown."
    )


def test_empty_rows_at_the_end_of_a_file_are_skipped():
    # Spreadsheet programs often end an export with rows of empty cells.
    summary = shown_summary(upload(open_app(), THREE_READINGS + b",,\n,,\n"))

    assert statistics(summary, "temperature") == {
        "Count": 3,
        "Missing": 0,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Mean": 22.0,
    }, "Empty rows at the end of the file change the summary."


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


def test_summary_shows_the_unit_of_each_measurement_from_the_settings():
    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert summary.loc["temperature", "Unit"] == "°C", (
        "The summary does not show the unit of temperature from the settings file."
    )
    assert summary.loc["pressure", "Unit"] == "hPa", (
        "The summary does not show the unit of pressure from the settings file."
    )


def test_a_changed_unit_in_the_settings_file_shows_in_the_summary(change_setting):
    change_setting('temperature = "°C"', 'temperature = "K"')

    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert summary.loc["temperature", "Unit"] == "K", (
        "A changed unit in the settings file does not show in the summary."
    )


def test_summary_counts_readings_above_the_standard_threshold():
    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert summary.loc["temperature", "Threshold"] == 22.0, (
        "The summary does not show the standard threshold from the settings file."
    )
    assert summary.loc["temperature", "Above threshold"] == 1, (
        "The summary does not count the readings above the threshold (24.0 only)."
    )


def test_a_changed_standard_threshold_changes_the_count(change_setting):
    change_setting("temperature = 22.0", "temperature = 19.0")

    summary = shown_summary(upload(open_app(), THREE_READINGS))

    assert summary.loc["temperature", "Above threshold"] == 3, (
        "A changed standard threshold in the settings file does not change the count."
    )


def test_applied_thresholds_change_the_count_in_the_summary():
    at = fill_in_threshold(
        upload(open_app(), THREE_READINGS), "temperature", 19.0, "Too warm"
    )

    summary = shown_summary(apply_thresholds(at))

    assert summary.loc["temperature", "Threshold"] == 19.0, (
        "The summary does not show the threshold filled in and applied."
    )
    assert summary.loc["temperature", "Above threshold"] == 3, (
        "The applied threshold does not change the count of readings above it."
    )
    assert summary.loc["temperature", "Note"] == "Too warm", (
        "The summary does not show the note filled in and applied."
    )


def test_thresholds_that_are_not_applied_leave_the_summary_unchanged():
    at = fill_in_threshold(upload(open_app(), THREE_READINGS), "temperature", 19.0)

    summary = shown_summary(at.run())

    assert summary.loc["temperature", "Threshold"] == 22.0, (
        "The summary changed before the thresholds were applied."
    )
    assert summary.loc["temperature", "Above threshold"] == 1, (
        "The count changed before the thresholds were applied."
    )


@pytest.mark.parametrize(
    ("old_line", "new_line", "what_is_wrong"),
    [
        pytest.param(
            'temperature = "°C"',
            "temperature = °C",
            "line",
            id="text without quotes",
        ),
        pytest.param(
            "temperature = 22.0",
            'temperature = "warm"',
            "temperature",
            id="threshold that is not a number",
        ),
        pytest.param("[thresholds]", "[treshold]", "treshold", id="misspelled section"),
        pytest.param(
            "[units]", 'units = "°C"', "units", id="section that is not a section"
        ),
    ],
)
def test_a_mistake_in_the_settings_file_says_what_is_wrong(
    change_setting, old_line: str, new_line: str, what_is_wrong: str
):
    change_setting(old_line, new_line)

    message = shown_error(upload(open_app(), THREE_READINGS))

    assert "settings.toml" in message and what_is_wrong in message, (
        f"The error message does not say what is wrong in the settings file: {message!r}"
    )


def test_the_summary_takes_only_thresholds_and_notes_from_the_table():
    # The page locks the measurement and unit columns, but the browser is the
    # only thing that enforces that lock.
    at = fill_in_table(
        upload(open_app(), THREE_READINGS),
        "temperature",
        _index="renamed",
        Unit="K",
        Threshold=19.0,
    )

    summary = shown_summary(apply_thresholds(at))

    assert list(summary.index) == ["temperature", "pressure"], (
        "A measurement name sent from the threshold table changed the summary."
    )
    assert summary.loc["temperature", "Unit"] == "°C", (
        "A unit sent from the threshold table overruled the settings file."
    )
    assert summary.loc["temperature", "Above threshold"] == 3, (
        "The applied threshold was lost after changing the measurement name."
    )


def test_the_settings_file_of_the_tool_can_be_read(monkeypatch):
    monkeypatch.setattr(settings, "SETTINGS_FILE", SETTINGS_FILE)

    at = upload(open_app(), THREE_READINGS)

    assert not at.error, f"settings.toml cannot be read: {at.error[0].value}"
    assert summary_on_page(at) is not None, (
        "The page shows no summary with the settings file of the tool."
    )


def test_a_changed_unit_shows_after_thresholds_were_applied(change_setting):
    at = apply_thresholds(
        fill_in_threshold(upload(open_app(), THREE_READINGS), "temperature", 19.0)
    )
    change_setting('temperature = "°C"', 'temperature = "K"')

    summary = shown_summary(at.run())

    assert summary.loc["temperature", "Unit"] == "K", (
        "After applying thresholds, a changed unit in the settings file no longer shows."
    )


def test_another_file_with_the_same_name_starts_with_the_standard_thresholds():
    at = apply_thresholds(
        fill_in_threshold(upload(open_app(), THREE_READINGS), "temperature", 19.0)
    )

    summary = shown_summary(
        upload(at, b"timestamp,temperature\n2026-01-01T00:00,25.0\n")
    )

    assert summary.loc["temperature", "Threshold"] == 22.0, (
        "Thresholds applied to one file carry over to another file with the same name."
    )
