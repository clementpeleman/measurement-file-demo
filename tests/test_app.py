"""Checks op het gedrag van de demotool, zoals een gebruiker hem gebruikt."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from meetbestand.voorbeelddata import geldig_meetbestand

APP = str(Path(__file__).resolve().parents[1] / "app.py")

DRIE_METINGEN = (
    b"tijdstip,temperatuur,druk\n"
    b"2026-01-01T00:00,20.0,1000\n"
    b"2026-01-01T01:00,22.0,1010\n"
    b"2026-01-01T02:00,24.0,1020\n"
)


def open_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    return at


def laad(at: AppTest, inhoud: bytes, naam: str = "meting.csv") -> AppTest:
    at.file_uploader[0].upload(naam, inhoud, "text/csv").run()
    assert not at.exception, f"De app gaf een technische fout: {at.exception}"
    return at


def test_geldig_meetbestand_toont_samenvatting_per_meetwaarde():
    at = laad(open_app(), DRIE_METINGEN)

    samenvatting = at.dataframe[0].value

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
    assert geldig_meetbestand(seed=7) == geldig_meetbestand(seed=7)
    assert geldig_meetbestand(seed=7) != geldig_meetbestand(seed=8)


def test_gegenereerd_meetbestand_geeft_samenvatting_voor_elke_meetwaarde():
    at = laad(open_app(), geldig_meetbestand(seed=7, rijen=24))

    samenvatting = at.dataframe[0].value

    assert list(samenvatting.index) == ["temperatuur", "druk", "vochtigheid"]
    assert (samenvatting["Aantal"] == 24).all()
