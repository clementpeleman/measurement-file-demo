"""Een meetbestand analyseren: van ruwe bytes naar een samenvatting per meetwaarde."""

from dataclasses import dataclass
from io import BytesIO

import pandas as pd

TIJDSTEMPELKOLOM = "tijdstip"


@dataclass(frozen=True)
class Resultaat:
    """De analyse van een geldig meetbestand.

    `samenvatting` heeft één rij per meetwaarde en de kolommen
    Aantal, Minimum, Maximum en Gemiddelde.
    """

    samenvatting: pd.DataFrame


def analyseer(inhoud: bytes) -> Resultaat:
    """Analyseer een meetbestand (CSV met een tijdstempelkolom en meetkolommen)."""
    metingen = pd.read_csv(BytesIO(inhoud), parse_dates=[TIJDSTEMPELKOLOM])
    meetwaarden = metingen.drop(columns=TIJDSTEMPELKOLOM)

    samenvatting = pd.DataFrame(
        {
            "Aantal": meetwaarden.count(),
            "Minimum": meetwaarden.min(),
            "Maximum": meetwaarden.max(),
            "Gemiddelde": meetwaarden.mean().round(2),
        }
    )
    samenvatting.index.name = "Meetwaarde"
    return Resultaat(samenvatting=samenvatting)
