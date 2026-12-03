"""The demo tool's page. The analysis itself lives in measurements.analysis."""

import streamlit as st

from measurements.analysis import MeasurementFileError, analyse
from measurements.sample_data import SAMPLES

st.title("Analyse a measurement file")

uploaded = st.file_uploader("Choose a measurement file (CSV)", type=["csv"])
sample = st.selectbox(
    "No file of your own? Try a sample file",
    list(SAMPLES),
    index=None,
    placeholder="Choose a sample file",
)

if uploaded is not None:
    name, content = uploaded.name, uploaded.getvalue()
elif sample is not None:
    name, content = sample, SAMPLES[sample]()
else:
    name, content = None, None

if content is not None:
    st.caption(f"Showing {name}")
    try:
        analysis = analyse(content)
    except MeasurementFileError as problem:
        st.error(str(problem))
    else:
        st.subheader("Summary per measurement")
        st.dataframe(analysis.summary.round(2))
        st.subheader("Measurements over time")
        st.line_chart(analysis.series)
