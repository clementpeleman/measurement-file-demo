---
name: prepare-draft-version
description: Prepare a draft version of a change so the maker can try it. Use when a change is ready to try, or when the maker asks to see, try or share their change. Makes sure a sample file in the app shows the change, runs the checks, pushes a draft/<short-name> branch, writes a plain-language summary, starts the app and asks the maker to try it. Gives the steps to release only after the maker says it works. Never releases.
---

# Prepare a draft version

A draft version is: a pushed `draft/<short-name>` branch on which the checks pass, a plain-language summary, and the running app to try. With the maker, call it "your draft" every time, as `AGENTS.md` says, and not "the draft version" or "your changed copy". You never release it: in the trials, the maker opens a pull request on GitHub and the researcher decides whether it is merged. With the maker, call that person "the researcher" every time, as `AGENTS.md` says. You never open or merge a pull request.

Follow these steps in order. They are for you: the maker does not see them. Do not name or number them in the chat, and do not announce what you will do next. Until step 6, tell the maker only what they will notice, as `AGENTS.md` asks, such as new sample files in the list, also when the agent app asks for an update: no lead-in before a command, no sentence that you are still working, and nothing that step 6 will say again. Step 6 is the one message that tells them the draft is ready.

## 1. Choose the sample files that show the change

The maker tries the draft by choosing a sample file in the list *No file of your own? Try a sample file*. List what the maker should see change, and pick a sample file for each. A change can have more than one: a fix that skips empty rows at the end of a file can also bring back the message for a reading without a time. The maker sees both only with a sample file for each.

For each one that no sample file shows, add one, so the maker never has to look for a file on their computer. The plan names the sample files you add, as `AGENTS.md` asks; if you need one the plan did not name, tell the maker and wait for their OK first:

- In `measurements/sample_data.py`, write a generator that starts from the generated readings, as the others do, takes the same `seed` and `rows`, and changes only what shows the change, such as three empty rows at the end.
- Add it to `SAMPLES` with a short file name that says what it shows, such as `empty-rows-at-end.csv`. The app lists it with the others. Add a row for it to the table of sample files in `README.md`.
- Do not change the existing sample files: every session uses the same ones.
- Commit the new sample files as a step of their own and tell the maker that the list has new sample files to try the change with. They go to GitHub with the change, like the rest of the tool.

Do not make practice files outside the list of sample files, such as a CSV file in the project folder or the Downloads folder: a maker cannot find them in the app, and the agent app may not let you write outside the project folder. The summary in step 4 is not a practice file.

## 2. Run the checks

```sh
uv run --locked pytest
```

This is the same command GitHub runs.

- All pass: go to step 3.
- One fails: read what behaviour the failing check names, fix your change, and run the checks again.
- If you are stuck (see `AGENTS.md`), **stop here and do not push**: without a push there is no draft. Tell the maker in plain language what does not work yet and what you tried. They can ask for help.

## 3. Commit and push the draft branch

Make sure you are on a `draft/<short-name>` branch, with a short name for the change in lowercase words joined by hyphens, such as `filter-by-date`. Create it if you are not.

```sh
git switch -c draft/<short-name>        # only if you are not on it yet
git add <the files you changed>         # only if something is not committed yet
git commit -m "<what changed, in one plain sentence>"
git push -u origin draft/<short-name>
```

GitHub runs the checks again on the pushed branch. If the push fails, tell the maker in plain language and stop.

## 4. Write the summary

Write the summary twice, with the same content, in `drafts/<short-name>/` (this folder is not committed):

- `summary.html`, by filling in `assets/summary-template.html` from this skill. The maker can open it in Claude Desktop's browser panel, also in an SSH session.
- `summary.md`, the same text in Markdown, for agents and editors that do not show HTML.

The summary has three short parts, without jargon or code:

1. **What changed:** what the maker will see differently, in a few sentences.
2. **Checks:** that all checks pass, without the number, and no more than the checks confirm. Read the checks that touch your change before you write this:
   - When no check covers the value you changed, such as a setting the checks replace with their own, say so: "all checks pass" then only says that nothing else broke.
   - For a check you added, say what it confirms and no more: if it confirms that <a part of the page> is shown, do not write that it shows <what the maker should see>.
   - When the change fills in or estimates values, say which numbers on the page then include them, such as "<the numbers> include the filled-in values".
   - Name what the checks do not cover, such as how something looks or feels in the browser.
3. **How to try it:** concrete steps in the app, with sample files only: no step with a file of the maker's own (see `AGENTS.md`). For each part of the page the maker uses, say where it is and what it is called on the page, such as "in the list *No file of your own? Try a sample file*, choose `missing-values.csv`, then look at the column *Missing* in the table *Summary per measurement*". For each step, say what the maker should see. Where the change shows in numbers, give the numbers, such as "*Count* shows 44 and *Missing* 4 for each measurement". Put first the one to three steps that show what the maker asked for, each with the number that shows it, such as "*Count* shows 24 instead of 48": a maker checks those few and skips the rest. After them, under "If you want to check more", the other steps, such as a sample file that should look the same as before, with its numbers too. Take the numbers from the analysis of that sample file, not from memory or an estimate. Write dates the way a maker reads them, such as 2 January 2026, not 2026-01-02. Where the maker types or picks a date in a field on the page, give it the way that field shows it, so they can match what they see. When a step names a reading by its number, such as in a message of the tool, say how to count: the first reading under the header is reading 1. Or give its date and time as well. End with one line for when the page does not load, such as "If the page does not load, tell me and I will start the app again."

## 5. Start the app

```sh
uv run streamlit run app.py --server.headless true
```

Run it in the background. Read the address it prints, usually http://localhost:8501; if it started at another port, use that one. Then check that the page answers, with the port filled in:

```sh
curl -sf --retry 10 --retry-connrefused --retry-delay 1 -o /dev/null http://localhost:<port>
```

It ends without output when the page answers.

If it ends with an error, start the app once more and check again. If it still does not answer, tell the maker in plain language that the app does not start yet, and stop here.

## 6. Ask the maker to try it

Tell the maker what changed and how to try it, with the address of the app, as in the summary. Say with the address that it opens their draft, which works only on this computer and only while the app runs. Say what changed as a change in the draft, such as "In your draft, <what changed>.", not "From now on, …", as `AGENTS.md` asks. In the chat, give only the first steps of the summary, the ones that show what the maker asked for, with their numbers. Leave the steps under "If you want to check more" out of the chat, and say in one line that there are more steps to check, which you give when the maker asks.

Then ask them to try it and to tell you whether it does what they asked. Only after that question, name a limit of the change the maker should know, in one sentence, such as a case it does not cover yet. Offer to do more only when the maker asks for it. End with one line: after trying it there is one more step to hand their draft to the researcher, and until then the tool everyone uses stays as it is. Do not give that step yet.

For a fix, start the message with one sentence on what was wrong, in the maker's words, even when the plan already said it. In the line at the end, say that the tool everyone uses keeps the bug until the researcher adds the fix. When someone else reported the bug, give a sentence the maker can send them, such as "<what was wrong> is fixed in a draft; until the researcher adds it, <what not to trust yet>."

Do not give the path of `summary.html` in the chat. Give it only when the maker asks for a written copy.

Stop here. Do not give the steps to release yet: a maker who gets both at once does not know which to do first. If the maker asks how to release it before trying it, say that trying it first is how they find out whether it does what they asked, and give step 7 if they still want to.

## 7. When the maker says it works: what to do next

Only when the maker has tried the draft and says it does what they asked.

The draft is not released. Releasing puts the change into the tool everyone uses. In the trials, the maker starts it by opening a pull request on GitHub: the pull request is how the draft goes to the researcher, not another version of the change. The researcher decides whether it is merged. You never open or merge a pull request.

Give the maker this link, with the owner and name of the repository on GitHub and the branch name filled in:

```
https://github.com/<owner>/<repository>/compare/main...draft/<short-name>?expand=1
```

Then tell them, in plain words, what to do and what they will see:

1. Open the link. If GitHub asks them to sign in, they sign in with their own account; if they cannot, they ask the researcher.
2. The page shows a title, a text box and the changes in the code below. They leave all of it as it is, and click the green button **Create pull request** itself, not the small arrow next to it.
3. GitHub opens the page of their pull request. Near the bottom, above the comment box, a box shows the checks. The same box has a button **Merge pull request**: they never click it, not even when it turns green after the checks pass, because the researcher decides what happens with the change. Then they look at the checks:
   - a yellow dot and "Some checks haven't completed yet": the checks are still running, usually for a minute or two. They wait and reload the page.
   - a green tick and "All checks have passed": go to 4.
   - a red cross and "Some checks were not successful": they come back to you and say so, such as "The checks on GitHub show a red cross", and do not tell the researcher yet. If this chat is closed by then, they open the folder in the agent app again and say the same, or ask the researcher. You fix the draft and push it to the same branch; the checks on the same page run again by themselves.
4. They copy the address of that page from the browser and send it to the researcher, the way the researcher asked them at the start of the session, such as by email or chat; if they do not know how, they ask the researcher. They add one sentence, such as "My change is ready: <address>". When the draft does something else than they first asked, the sentence says so in a few words, such as "My change is ready: <address>. I asked for <what they asked>; instead it <what the draft does>, because <why, in a few words>."
5. That ends their part. The researcher decides what happens with the change; the tool everyone uses stays as it is until then.

Say this in the maker's words, with the warning about **Merge pull request** in step 3, before the checks: a maker following the steps sees the button there. Fill in the sentence for the researcher yourself when the change differs from what the maker asked, so they can copy it. Where the address goes, say in the maker's words what to put there, such as "[paste the address of the page here]", so they do not send the placeholder as it is. Explain "pull request" once, as how their draft goes to the researcher: a request on GitHub to add it to the tool everyone uses, not another version of their change. Leave out "branch", and keep calling the change "your draft" before and after the pull request.

If the maker says something is not right, ask what they expected and what they saw. Change the draft and prepare it again from step 1.
