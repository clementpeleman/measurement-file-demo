"""The demo tool's page. The analysis itself lives in measurements.analysis."""

import hashlib

import pandas as pd
import streamlit as st

from measurements.analysis import MeasurementFileError, analyse
from measurements.sample_data import SAMPLES
from measurements.settings import Settings, SettingsError, load_settings


def threshold_table(
    file_id: str, measurements: pd.Index, settings: Settings
) -> pd.DataFrame:
    """A table to fill in a threshold and a note per measurement.

    The table sits in a form: the page only reloads when the user applies
    the table, not after every cell. Returns the units from the settings with
    the thresholds and notes as last applied for this file, or else the
    standard thresholds from the settings.
    """
    standard = pd.DataFrame(
        {
            "Unit": [settings.units.get(m, "") for m in measurements],
            "Threshold": [settings.thresholds.get(m) for m in measurements],
            "Note": "",
        },
        index=measurements,
    )
    applied_key = f"applied thresholds for {file_id}"

    with st.form("thresholds"):
        filled_in = st.data_editor(
            standard,
            key=f"threshold table for {file_id}",
            disabled=["_index", "Unit"],
            column_config={
                "Threshold": st.column_config.NumberColumn("Threshold"),
                "Note": st.column_config.TextColumn("Note"),
            },
        )
        if st.form_submit_button("Apply thresholds"):
            # Only thresholds and notes are filled in; measurements and units
            # always come from the file and the settings.
            st.session_state[applied_key] = {
                "Threshold": filled_in["Threshold"].to_numpy(),
                "Note": filled_in["Note"].to_numpy(),
            }

    applied = st.session_state.get(applied_key)
    return standard if applied is None else standard.assign(**applied)


st.title("Analyse a measurement file")

uploaded = st.file_uploader("Choose a measurement file (CSV)", type=["csv"])
sample = st.selectbox(
    "No file of your own? Try a sample file",
    list(SAMPLES),
    index=None,
    placeholder="Choose a sample file",
)

try:
    settings = load_settings()
except SettingsError as problem:
    st.error(str(problem))
    st.stop()

if uploaded is not None:
    name, content = uploaded.name, uploaded.getvalue()
elif sample is not None:
    name, content = sample, SAMPLES[sample]()
else:
    name, content = None, None

if name is not None and content is not None:
    st.caption(f"Showing {name}")
    try:
        analysis = analyse(content)
    except MeasurementFileError as problem:
        st.error(str(problem))
    else:
        summary_area = st.container()

        st.subheader("Thresholds and notes")
        # The same name can belong to another file, so the content counts too.
        file_id = f"{name} {hashlib.sha256(content).hexdigest()[:12]}"
        table = threshold_table(file_id, analysis.summary.index, settings)
        thresholds = table["Threshold"].dropna().astype(float).to_dict()

        summary = analysis.summary.round(2)
        summary.insert(0, "Unit", table["Unit"])
        summary["Threshold"] = table["Threshold"]
        summary["Above threshold"] = analysis.count_above(thresholds)
        summary["Note"] = table["Note"]
        with summary_area:
            st.subheader("Summary per measurement")
            st.dataframe(summary)

        st.subheader("Measurements over time")
        # One chart per measurement: on a shared axis, air pressure (around
        # 1000 hPa) would flatten temperature and humidity into straight lines.
        for measurement in analysis.series.columns:
            unit = table.loc[measurement, "Unit"]
            st.line_chart(
                analysis.series[measurement],
                y_label=f"{measurement} ({unit})" if unit else measurement,
                height=200,
            )
