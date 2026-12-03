"""The demo tool's page. The analysis itself lives in measurements.analysis."""

import streamlit as st

from measurements.analysis import MeasurementFileError, analyse

st.title("Analyse a measurement file")

uploaded = st.file_uploader("Choose a measurement file (CSV)", type=["csv"])

if uploaded is not None:
    try:
        analysis = analyse(uploaded.getvalue())
    except MeasurementFileError as problem:
        st.error(str(problem))
    else:
        st.subheader("Summary per measurement")
        st.dataframe(analysis.summary.round(2))
