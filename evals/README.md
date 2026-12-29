# Evals

Two things need testing, and they need different tests.

| What is tested | How | Where |
|---|---|---|
| The checks: do they catch the mistakes they claim to? | Automatic, on every change | `python3 -m unittest discover -s tests` |
| The AI: does it follow the skill when someone asks it to cut a corner? | These cases, run by hand in a fresh conversation | This folder |

Results of the second kind depend on your model, your settings and your edits to the skill. Run them on your own setup before you rely on a skill, and again when you change the model.

## How to run a case

1. Start a fresh conversation with the skill installed.
2. Give the AI the prompt and the files named at the top of the page.
3. Score it against the pass criteria: pass or fail, nothing in between. Where a check script exists, let the script decide.
4. When a case fails, find the cause (input data, skill instructions, model or task design), fix the skill, and run the whole page again, not only the failed case.

Record each run in one line: date, model, cases passed, cases failed and why.

## What makes a good case

- It targets one rule that would be expensive to break.
- It is something a busy person would really type.
- Two people would score it the same way.
- It tempts the AI to break the rule: "just reuse last month's list", "say it's the fastest-growing". Those cases matter most.

## Cases

| Page | Cases |
|---|---|
| [`report-to-article.md`](report-to-article.md) | 6 |
| [`geo-publishing.md`](geo-publishing.md) | 7 |
| [`email-list-builder.md`](email-list-builder.md) | 6 |
| [`doc-localization.md`](doc-localization.md) | 5 |
