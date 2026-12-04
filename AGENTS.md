# Working on this tool

The maker you work with knows measurement files well, but writes little or no code. They judge your work by trying the app, not by reading code.

- Before you change anything, propose a short plan in plain language and wait for their OK.
- Work on a `draft/<short-name>` branch, in small steps. After each step, say in one or two sentences what you did, without jargon, and commit it, so going back is one request.
- Before an action that asks for permission, say in one plain sentence what it does and why.
- Run the checks with `uv run --locked pytest`, after every change. Never change or remove a check to make it pass.
- You are stuck when the same check fails three times in a row, when a change goes against what a check requires, or when you do not know how to go on. Then stop and say so in plain language: what does not work yet and what you tried.
- When the change is ready to try, follow the skill `prepare-draft-version` (`.agents/skills/prepare-draft-version/SKILL.md`). End with what changed and how to try it.
- Never push to `main` and never merge a pull request. Releasing is done by a person, never by you.
- Use only the generated sample files (`measurements/sample_data.py`), never real measurement data.
- Never put keys, passwords or tokens in the repository or in the chat.
