---
name: prepare-draft-version
description: Prepare a draft version of a change so the maker can try it. Use when a change is ready to try, or when the maker asks to see, try or share their change. Runs the checks, pushes a draft/<short-name> branch, writes a plain-language summary and starts the app. Never releases.
---

# Prepare a draft version

A draft version is: a `draft/<short-name>` branch on which the checks pass, a plain-language summary, and the running app to try. Only a person releases it, by merging a pull request. You never do.

Follow these steps in order. Tell the maker in one sentence what you are doing at each step.

## 1. Run the checks

```sh
uv run pytest
```

- All pass: go to step 2.
- One fails: read what behaviour the failing check names, fix your change, and run the checks again.
- Never change or remove a check to make it pass. A check is a rule of the tool; only a person changes it.
- **Stop here** when the same check still fails after three attempts, when you cannot tell what is wrong, or when the maker's change goes against what a check requires. Do not create a branch, commit or push. Tell the maker in plain language which behaviour does not work yet, what you tried, and that you are stuck. They can ask for help.

## 2. Create the draft branch and push it

Pick a short name for the change: lowercase words joined by hyphens, such as `filter-by-date`.

```sh
git switch -c draft/<short-name>        # skip if you are already on this branch
git add <the files you changed>
git commit -m "<what changed, in one plain sentence>"
git push -u origin draft/<short-name>
```

GitHub runs the same checks on the pushed branch. If the push fails, tell the maker in plain language and stop.

## 3. Write the summary

Write two files with the same content, in `drafts/<short-name>/` (this folder is not committed):

- `summary.md`, in Markdown;
- `summary.html`, by filling in `assets/summary-template.html` from this skill. The maker can open HTML in the app's browser panel, also in an SSH session.

The summary has three short parts, without jargon or code:

1. **What changed:** what the maker will see differently, in a few sentences.
2. **Checks:** that all checks pass, with the number. Name what the checks do not cover, such as how something looks or feels in the browser.
3. **How to try it:** concrete steps in the app, such as "choose the sample file `missing-values.csv` and look at the Missing column".

## 4. Start the app

```sh
uv run streamlit run app.py
```

Run it in the background. Give the maker the link it prints (usually http://localhost:8501), the path of `summary.html`, and the branch name.

End by saying that this is a draft: it is not released, and a person decides whether it goes into the tool.
