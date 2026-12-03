"""Checks op het gedrag van de demotool.

Er zijn twee testplekken, afgesproken in de spec:
- de app zoals een gebruiker hem gebruikt (via Streamlit AppTest);
- de voorbeelddata: dezelfde seed geeft altijd hetzelfde bestand.
Interne functies van de analyse worden niet apart getest.
"""

import hashlib
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from meetbestand.voorbeelddata import geldig_meetbestand

APP = str(Path(__file__).resolve().parents[1] / "app.py")

DRIE_METINGEN = (
    b"tijdstip,temperatuur,druk\n"
    b"2026-01-01T00:00,20.0,1000\n"
    b"2026-01-01T01:00,22.0,1010\n"
    b"2026-01-01T02:00,24.0,1020\n"
)

# Vingerafdruk van geldig_meetbestand(seed=7). Verandert die, dan krijgt
# elke sessie andere voorbeelddata: pas dit alleen bewust aan.
VINGERAFDRUK_SEED_7 = "649a009f58cca6a91339eda7197dc93e6bc68027e64ead6b7cda0c343d4fda42"


def open_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    return at


def laad(at: AppTest, inhoud: bytes) -> AppTest:
    at.file_uploader[0].upload("meting.csv", inhoud, "text/csv").run()
    assert not at.exception, f"De app gaf een technische fout: {at.exception}"
    return at


def getoonde_samenvatting(at: AppTest) -> pd.DataFrame:
    assert at.dataframe, "De pagina toont geen samenvatting."
    return at.dataframe[0].value


def test_geldig_meetbestand_toont_samenvatting_per_meetwaarde():
    samenvatting = getoonde_samenvatting(laad(open_app(), DRIE_METINGEN))

    assert samenvatting.loc["temperatuur"].to_dict() == {
        "Aantal": 3,
        "Minimum": 20.0,
        "Maximum": 24.0,
        "Gemiddelde": 22.0,
    }
    assert samenvatting.loc["druk"].to_dict() == {
        "Aantal": 3,
        "Minimum": 1000.0,
        "Maximum": 1020.0,
        "Gemiddelde": 1010.0,
    }


def test_gegenereerd_meetbestand_is_bij_dezelfde_seed_identiek():
    bestand = geldig_meetbestand(seed=7)

    assert hashlib.sha256(bestand).hexdigest() == VINGERAFDRUK_SEED_7, (
        "De voorbeelddata voor seed 7 is veranderd."
    )
    assert bestand != geldig_meetbestand(seed=8)


def test_gegenereerd_meetbestand_geeft_samenvatting_voor_elke_meetwaarde():
    samenvatting = getoonde_samenvatting(
        laad(open_app(), geldig_meetbestand(seed=7, rijen=24))
    )

    assert list(samenvatting.index) == ["temperatuur", "druk", "vochtigheid"]
    assert (samenvatting["Aantal"] == 24).all()
