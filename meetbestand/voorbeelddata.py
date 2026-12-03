"""Reproduceerbare voorbeeldmeetbestanden, gemaakt uit een vaste seed.

Gebruik vanaf de commandoregel:

    uv run python -m meetbestand.voorbeelddata <map>
"""

import math
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

from meetbestand.analyse import TIJDSTIPKOLOM

START = datetime(2026, 1, 1)
STANDAARD_SEED = 42


def geldig_meetbestand(seed: int = STANDAARD_SEED, rijen: int = 48) -> bytes:
    """Een geldig meetbestand: één meting per uur voor temperatuur, druk en vochtigheid."""
    toeval = random.Random(seed)
    regels = [f"{TIJDSTIPKOLOM},temperatuur,druk,vochtigheid"]
    for uur in range(rijen):
        tijdstip = (START + timedelta(hours=uur)).strftime("%Y-%m-%dT%H:%M")
        dagritme = math.sin(2 * math.pi * uur / 24)
        temperatuur = 20 + 3 * dagritme + toeval.gauss(0, 0.5)
        druk = 1013 + toeval.gauss(0, 2)
        vochtigheid = 50 - 8 * dagritme + toeval.gauss(0, 2)
        regels.append(f"{tijdstip},{temperatuur:.1f},{druk:.1f},{vochtigheid:.1f}")
    return ("\n".join(regels) + "\n").encode("utf-8")


def schrijf_voorbeelden(map_: Path, seed: int = STANDAARD_SEED) -> list[Path]:
    """Schrijf de voorbeeldbestanden naar een map en geef hun paden terug."""
    map_.mkdir(parents=True, exist_ok=True)
    pad = map_ / "geldig.csv"
    pad.write_bytes(geldig_meetbestand(seed))
    return [pad]


if __name__ == "__main__":
    doel = Path(sys.argv[1] if len(sys.argv) > 1 else "voorbeelden")
    for pad in schrijf_voorbeelden(doel):
        print(pad)
