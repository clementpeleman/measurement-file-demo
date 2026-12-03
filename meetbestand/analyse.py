"""Een meetbestand analyseren: van ruwe bytes naar een samenvatting per meetwaarde."""

from dataclasses import dataclass
from io import BytesIO

import pandas as pd

TIJDSTIPKOLOM = "tijdstip"


@dataclass(frozen=True)
class Resultaat:
    """De analyse van een geldig meetbestand.

    `samenvatting` heeft één rij per meetwaarde en de kolommen
    Aantal, Minimum, Maximum en Gemiddelde.
    """

    samenvatting: pd.DataFrame


def analyseer(inhoud: bytes) -> Resultaat:
    """Analyseer een meetbestand (CSV met een kolom tijdstip en meetkolommen)."""
    metingen = pd.read_csv(BytesIO(inhoud), parse_dates=[TIJDSTIPKOLOM])
    meetwaarden = metingen.drop(columns=TIJDSTIPKOLOM)

    samenvatting = pd.DataFrame(
        {
            "Aantal": meetwaarden.count(),
            "Minimum": meetwaarden.min(),
            "Maximum": meetwaarden.max(),
            "Gemiddelde": meetwaarden.mean(),
        }
    )
    samenvatting.index.name = "Meetwaarde"
    return Resultaat(samenvatting=samenvatting)
