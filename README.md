# Measurement file demo tool

A small demo tool that loads a measurement file and shows a summary per measurement. It is a practice tool for trials in which domain experts change a tool with a coding agent. All data is generated.

## Run

You only need [uv](https://docs.astral.sh/uv/). uv installs the right Python version and the packages in an isolated environment for this project.

```sh
uv run streamlit run app.py
```

The app opens in your browser. Upload a measurement file, or choose one of the sample files in the app. The page shows a summary per measurement and a chart over time for each measurement.

## Sample files

The app offers the sample files itself. To get them as files:

```sh
uv run python -m measurements.sample_data samples
```

This writes the sample files below to `samples/`. The same seed always gives the same files.

| File | What the app shows |
| --- | --- |
| `valid.csv` | A summary and a chart over time per measurement. |
| `missing-values.csv` | A summary in which empty cells count as missing, not as zero. |
| `broken.csv` | An error: the `timestamp` column is missing. |
| `semicolon.csv` | An error: semicolons between columns and decimal commas are not supported. |

A measurement file is a CSV with:
- a `timestamp` column with a date and time per reading, like `2026-01-01T13:00`;
- one numeric column per measurement, where empty cells are missing values;
- commas between columns and a decimal point.

When a file does not fit, the app says in plain language what is wrong. It never shows a technical error.

## Settings

`settings.toml` holds the unit and the standard threshold of each measurement. Every setting has a short explanation next to it. Change a value, save the file and reload the app to see the effect. When the file has a mistake, the app says where.

In the app you can fill in another threshold and a note per measurement in a table. The summary only changes once you click **Apply thresholds**; it then counts how many readings are above each threshold.

## Checks

```sh
uv run --locked pytest
```

The checks test the app's behaviour the way a user uses it: offer a file and look at what the page shows. When a check fails, its message says which behaviour is wrong.

## Working with a coding agent

`AGENTS.md` tells any coding agent how to work with a maker who writes little code. The skill `prepare-draft-version` (in `.agents/skills`, linked from `.claude/skills` for Claude Code) prepares a draft version the same way every time. `.claude/settings.json` lets Claude Code run the checks, the app, the check that the app answers and the git commands of that skill without asking, and refuses `gh`, pushes to `main` and force pushes.

## From change to main branch

The main branch is protected. Nobody can push to it directly, not even an agent with full access. A change goes like this:

1. Work on a branch called `draft/<short-name>` and push it. GitHub runs the checks with the same command as above (`uv run --locked pytest`); the result shows next to the branch and its commits.
2. Open a pull request to `main`. It can only be merged once the checks pass.

The checks run on GitHub's own machines. They need no secrets or keys.
