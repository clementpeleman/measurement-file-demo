"""The demo tool's page. The analysis itself lives in measurements.analysis."""

import streamlit as st

from measurements.analysis import analyse

st.title("Analyse a measurement file")

uploaded = st.file_uploader("Choose a measurement file (CSV)", type=["csv"])

if uploaded is not None:
    analysis = analyse(uploaded.getvalue())
    st.subheader("Summary per measurement")
    st.dataframe(analysis.summary.round(2))
