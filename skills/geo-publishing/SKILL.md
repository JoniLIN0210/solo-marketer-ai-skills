---
name: geo-publishing
description: Plan, write, check and track content that helps AI assistants and AI search find, describe and cite a brand accurately (generative engine optimisation, GEO). Use for question-led posts on open platforms, brand fact pages, site files such as llms.txt and sitemaps, measuring how AI assistants describe the brand, and correcting wrong answers. Do not use for paid ads.
---

# GEO publishing

Goal: when a buyer asks an AI assistant, the brand appears, is described correctly, and the answer cites a source you control.

Those are three different problems. Work out which one you have before writing anything.

| What the baseline shows | The problem | Start with |
|---|---|---|
| The brand is not mentioned | Assistants cannot find your content | Step 2, foundations |
| Mentioned, but described wrongly | Assistants rely on someone else's version | [`references/fix-wrong-answers.md`](references/fix-wrong-answers.md) |
| Described correctly, your content never cited | Your pages are not quotable | [`references/post-format.md`](references/post-format.md) |

## Order of authority

1. The user's request in this task.
2. The approved facts file and content already cleared for public release.
3. The rules in this skill.
4. Past batches. Use them to avoid repeats, never as a source of facts.

## Hard rules

- Every number and claim comes from the approved facts file ([`references/brand-facts.md`](references/brand-facts.md)). If it is not there, it does not go in the post.
- One post answers one real question. No title repeats, or nearly repeats, an earlier one.
- The first paragraph answers the question by itself and names the brand and the source. It may be the only part an assistant quotes.
- Never publish gated or private information to win a citation.
- Drafting, saving a draft, submitting and publishing are separate permissions. "Prepare this batch" covers drafting only.
- "Submitted" is not "published". Record "published" only with a public link.
- Do not post the same text on several platforms, invent user questions or answers, or write as an unaffiliated user.

## Workflow

1. **Baseline.** Ask the target assistants a fixed set of questions, record the answers, and score them. See [`references/answer-retest.md`](references/answer-retest.md). Do this before publishing; it cannot be reconstructed later.
2. **Foundations.** Put the brand's core facts on crawlable pages. Work through [`references/site-checklist.md`](references/site-checklist.md).
3. **Choose questions.** Collect and rank them with [`references/question-map.md`](references/question-map.md). Drop any question you have no approved evidence for. Then choose the platform: assistants read different ones. For China, start from [`references/china-platforms.md`](references/china-platforms.md).
4. **Write one batch.** Follow [`references/post-format.md`](references/post-format.md). Check each title against the log before writing the body.
5. **Check the batch.** Run the script below. Fix every problem and run it again. Do not hand over a batch that stops.
6. **Hand over.** A person publishes. Log each post in [`references/publish-log.md`](references/publish-log.md) with its real status.
7. **Re-test.** Two to four weeks later, ask the same questions to the same assistants and compare the two rounds.
8. **Fix the claims that are wrong.** The scorecard lists them by how many assistants repeat them. The next batch starts there.

## The scripts

Both need Python 3.9+ and nothing else.

```bash
# Before publishing: repeats, copied text, buried answers, unapproved numbers, false "published"
python3 scripts/check_batch.py --posts ./batch-03 --facts brand-facts.csv \
  --log publish-log.csv --brand "Kestrel Home Insights"

# After re-testing: mention, accuracy and own-source rates for each round
python3 scripts/score_answers.py --answers answers.csv --out scorecard.md
```

`check_batch.py` reads what a script can judge. It cannot tell whether an answer is useful or a question is worth asking. A person still reads every post.

## Configuration

<!-- CONFIGURE -->

- Brand name exactly as it should appear: <...>
- Approved facts file and who approves changes: <...>
- Platforms, with the date their rules were last checked: <...>
- Assistants to test, limited to the ones your buyers use: <...>
- Re-test interval: <two to four weeks>

## Definition of done

- `check_batch.py` reports 0 problems.
- A person has read every post and decided what to publish.
- Counts reconcile: planned = published + submitted + under review + rejected + draft.
- The date of the next re-test is set.
