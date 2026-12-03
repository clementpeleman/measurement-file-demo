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

This writes the sample files below to `samples/`. The same seed always gives the same files.

| File | What the app shows |
| --- | --- |
| `valid.csv` | A summary per measurement. |
| `missing-values.csv` | A summary in which empty cells count as missing, not as zero. |
| `broken.csv` | An error: the `timestamp` column is missing. |
| `semicolon.csv` | An error: semicolons between columns and decimal commas are not supported. |

A measurement file is a CSV with:
- a `timestamp` column;
- one numeric column per measurement, where empty cells are missing values;
- commas between columns and a decimal point.

When a file does not fit, the app says in plain language what is wrong. It never shows a technical error.

## Checks

```sh
uv run pytest
```

The checks test the app's behaviour the way a user uses it: offer a file and look at what the page shows. When a check fails, its message says which behaviour is wrong.
