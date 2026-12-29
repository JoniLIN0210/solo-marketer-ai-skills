# Solo Marketer AI Skills

Turn one English report from headquarters into leads in China: four AI skills that cover the way from translation to the right inbox.

```text
English report  →  Chinese material  →  public article  →  cited by AI  →  sent to the right people
                   doc-localization     report-to-article   geo-publishing   email-list-builder
```

Global companies rarely lack content. The hard part is making it work in a local market, usually with a very small team. Translation alone does not do it: the terms sound foreign, the article ends when the reader closes it, Chinese AI assistants look in places HQ has never heard of, and the email goes to whoever is in the database.

| Step | The usual problem | What the skill does |
|---|---|---|
| 1. [`doc-localization`](skills/doc-localization/) | Terms change from page to page, and Chinese text breaks the layout | Follows one industry glossary, keeps the design, checks every page |
| 2. [`report-to-article`](skills/report-to-article/) | People read the article, and nobody leaves a contact | Plans three steps, from article to summary to demo, [each with a reason to take the next](skills/report-to-article/references/next-step.md) |
| 3. [`geo-publishing`](skills/geo-publishing/) | The same post goes everywhere, and AI still does not cite it | Answers one real question per post, publishes [where each assistant looks](skills/geo-publishing/references/china-platforms.md), then measures the answers |
| 4. [`email-list-builder`](skills/email-list-builder/) | A mass email, and few of the readers care | [Draws the supply chain](skills/email-list-builder/references/topic-map.md) for the topic first, then finds who belongs on it |

Each skill also works alone, and in other markets: replace the glossary, the platform map and the segments with your own.

These skills come from daily marketing work at a B2B data company, across content, lead generation, email, events and sales support. Company details have been removed, and every example uses a fictional company.

## Why skills, not prompts

A prompt helps once. A skill keeps what you have learned, so every run follows the same standard, and a new colleague or a new AI tool can pick it up. Each skill here holds:

- **The method**: the steps, the sources that count, and the format that worked.
- **The judgement**: what must never be published, and which steps need a person.
- **The quality check**: a small script for the mistakes that cost the most.

You can see the checks at work with one command. It needs Python 3.9 or later and nothing else.

```text
$ python3 demo.py

report-to-article
  clean article: passed
  broken article: stopped, 8 problems
    - line 9: 74% has no row in the verification table
    - line 13: 38% is on the withheld list; it belongs to the paid report
    ...
```

## Use one

1. Pick the skill closest to something you do every week.
2. Install it.
   - Claude Code: copy the skill folder into `.claude/skills/` in your project, or `~/.claude/skills/` for all projects.
   - Claude apps: zip the skill folder and upload it as a custom skill.
   - Other AI tools: add a line to `AGENTS.md`, such as `For email lists, follow skills/email-list-builder/SKILL.md.`
3. Fill in the parts marked `CONFIGURE`: your blocked sources, segments, glossary and limits.
4. Run its cases in [`evals/`](evals/) before relying on it. They tempt the AI to cut corners.

## Build your own

| Read | For |
|---|---|
| [`docs/playbook.md`](docs/playbook.md) | The method in five steps, including how to turn a rule into a check |
| [`docs/task-selection.md`](docs/task-selection.md) | Which tasks deserve a skill, and which should stay with a person |
| [`skill-template/`](skill-template/) | A blank skill to copy |
| [`docs/team-rollout.md`](docs/team-rollout.md) | A two-week pilot and a 90-minute session for a team |
| [`docs/measuring-impact.md`](docs/measuring-impact.md) | Adoption, time, quality and business results |
| [`tools/sanitize_check.py`](tools/sanitize_check.py) | Finding names you must not publish before you share your own skills |

## Tests

```bash
python3 -m unittest discover -s tests
```

42 tests cover the checks, the examples and the links between files. Python 3.9 or later.

## About

Built by Joni Lin, a B2B marketer who builds AI workflows and small products. [中文说明](README_zh.md) · [MIT license](LICENSE)
