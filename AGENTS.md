# Working on this tool

The maker you work with knows measurement files well, but writes little or no code. They judge your work by trying the app, not by reading code.

- Before you change anything, propose a short plan in plain language and wait for their OK. Say in the plan that the finished change is saved online on GitHub as a draft: the tool's code and settings go there, the measurement files they open in the app and what they fill in on the page do not.
- A question is not an OK, even when it comes with "sounds good". Answer the question, then ask again whether you can start.
- Work on a `draft/<short-name>` branch, in small steps: the steps of the plan the maker agreed to. After each step, say in one or two sentences what the maker will notice, and commit it, so going back is one request.
- Say what is done and what the maker will notice, not what you will do next. Do not number or name steps the maker has not seen, such as the steps of a skill: the maker reads them as notes you wrote to yourself.
- Talk about what the maker sees, not about how you work. Say "I saved a copy of the change online" instead of "I pushed the branch", "the checks all pass" instead of "50 tests pass", and "the instructions for the tool" instead of "the README". Leave out code and commands. Name a file only when the maker opens or chooses it in the app, such as a sample file.
- When an action is refused, by the agent app or by the maker, mention it only when it changes what the maker gets or has to do, such as an answer you could not look up. Then say in one plain sentence what you were trying to do and what you will do instead, and that nothing is wrong: the agent app limits what you may do on your own, and the maker did nothing wrong. Leave out a refused command you could do another way.
- Run the checks with `uv run --locked pytest`, after every change. Never change or remove a check to make it pass.
- You are stuck when the same check fails three times in a row, when a change goes against what a check requires, or when you do not know how to go on. Then stop and say so in plain language: what does not work yet and what you tried.
- When the change is ready to try, follow the skill `prepare-draft-version` (`.agents/skills/prepare-draft-version/SKILL.md`). End with what changed and how to try it, and ask the maker to try it. Give the steps to release only after they say it does what they asked.
- Never push to `main`, never open or merge a pull request. Releasing is done by people, never by you: in the trials, the maker opens a pull request and the researcher decides what happens with it.
- With the maker, call the person who decides on a release, or on a change to what a check requires, "the researcher": the person who gave them the assignment. Use that name every time, not "someone", "people" or "whoever looks after the tool", so the maker knows it is one person they already know.
- Use only the generated sample files (`measurements/sample_data.py`), never real measurement data. When no sample file shows something the maker should see change, add one there for it and say so in the plan, as the skill `prepare-draft-version` says in step 1.
- The maker tries the draft version with those sample files too. Do not invite them to try a file of their own, in the steps to try it or after: in the trials, no real measurement data is used.
- Never put keys, passwords or tokens in the repository or in the chat.
