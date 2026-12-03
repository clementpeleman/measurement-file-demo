# Measurement file demo tool

A small demo tool that loads a measurement file and shows a summary per measurement. It is a practice tool for trials in which domain experts change a tool with a coding agent. All data is generated.

## Run

You only need [uv](https://docs.astral.sh/uv/). uv installs the right Python version and the packages in an isolated environment for this project.

```sh
uv run streamlit run app.py
```

The app opens in your browser.

## Sample files

```sh
uv run python -m measurements.sample_data samples
```

This writes `samples/valid.csv`. The same seed always gives the same file.

A measurement file is a CSV with:
- a `timestamp` column;
- one numeric column per measurement.

## Checks

```sh
uv run pytest
```

The checks test the app's behaviour the way a user uses it: offer a file and look at what the page shows. When a check fails, its message says which behaviour is wrong.
