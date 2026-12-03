# Meetbestand-demotool

Een kleine demotool om een meetbestand te laden en per meetwaarde een samenvatting te zien. Ze dient als oefentool voor proeven waarin vakexperts met een coding-agent een tool aanpassen. Alle data is zelf gegenereerd.

## Starten

Je hebt alleen [uv](https://docs.astral.sh/uv/) nodig. uv installeert zelf de juiste Python-versie en de pakketten in een afgescheiden omgeving voor dit project.

```sh
uv run streamlit run app.py
```

De app opent in je browser.

## Voorbeeldbestanden

```sh
uv run python -m meetbestand.voorbeelddata voorbeelden
```

Dit schrijft `voorbeelden/geldig.csv`. Dezelfde seed geeft altijd hetzelfde bestand.

Een meetbestand is een CSV met:
- een kolom `tijdstip`;
- een kolom per meetwaarde, met getallen.

## Checks

```sh
uv run pytest
```

De checks testen het gedrag van de app zoals een gebruiker hem gebruikt: een bestand aanbieden en kijken wat de pagina toont. Faalt een check, dan zegt de melding welk gedrag niet klopt.
