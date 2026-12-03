"""De pagina van de demotool. De analyse zelf zit in meetbestand.analyse."""

import streamlit as st

from meetbestand.analyse import analyseer

st.title("Meetbestand analyseren")

bestand = st.file_uploader("Kies een meetbestand (CSV)", type=["csv"])

if bestand is not None:
    resultaat = analyseer(bestand.getvalue())
    st.subheader("Samenvatting per meetwaarde")
    st.dataframe(resultaat.samenvatting.round(2))
