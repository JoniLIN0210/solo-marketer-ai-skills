---
name: report-to-article
description: Turn a paid research report (PDF, slides or document) into a public article that informs readers and drives sign-ups for the full report, without publishing detail that should stay behind the paywall. Use for newsletter articles, blog posts, report teasers and article series built from research. Do not use for press releases or opinion pieces with no source report.
---

# Report to article

Goal: a public article that is accurate to the source, useful on its own, and leaves enough out that the full report is still worth requesting.

## Order of authority

1. The user's request in this task.
2. The source report, the project's templates and confirmed facts.
3. The rules in this skill and [`references/configuration.md`](references/configuration.md).
4. Past articles. Reuse their structure, not their facts.

## Hard rules

- Every factual statement in the article appears in the verification table with a page or slide reference. If a claim cannot be traced, remove it, soften it, or mark it "to confirm".
- Never cite block-listed sources, including third-party reports where a block-listed organisation was a data or research partner.
- Stay within the public disclosure tier. Judge the article as a whole: several harmless numbers together can reveal what the paid report sells.
- Keep the source's scope. A regional finding stays regional; a category finding stays in its category.
- Do not add words the source does not support, such as "first", "fastest" or "leading".
- The call to action promises only what actually exists (a real form, a real report, a real contact route).

## Workflow

1. **Read everything.** Read the full report, including charts, footnotes and images. For slides and PDFs, look at each page as an image as well as the extracted text; extraction often drops chart labels and footnotes.
2. **Build a fact ledger.** For each usable fact record: page, original wording, scope (time, market, sample, unit), what it supports, and its disclosure tier. Use [`references/verification-table.md`](references/verification-table.md).
3. **Plan the next step.** Sort the facts into what the article, the summary and the demo will each give the reader. See [`references/next-step.md`](references/next-step.md).
4. **Select before writing.** Choose a small number of public facts that tell one story: what is changing, the evidence, and what it means for the reader. Leave detailed breakdowns, full rankings and complete lists for the report.
5. **Write.** Lead with the change or problem the reader cares about. Then say what the report covers and move into the excerpt. Keep a neutral, informed tone. Let the evidence carry the argument instead of telling readers what to do.
6. **Verify.** Fill the "used in article" column of the ledger. Every sentence with a fact must map to a row. Then run the script below, fix every problem, and run it again.
7. **Package.** Deliver three files:
   - `01_<topic>_article.md`: the article.
   - `02_<topic>_verification.md`: the completed verification table.
   - `03_<topic>_titles-images-notes.md`: up to three distinct title options, image positions with page references, disclosure notes and open questions.

## The script

[`scripts/check_article.py`](scripts/check_article.py) compares the article, the verification table and the report. Python 3.9+, no extra packages.

```bash
python3 scripts/check_article.py \
  --article 01_topic_article.md --table 02_topic_verification.md \
  --source report.md --blocked "Competitor A; Competitor B"
```

It stops on numbers with no row in the table, rows whose page does not contain the number, withheld or unconfirmed facts, claim words the source never uses, and block-listed names.

It checks numbers and words, not meaning. "Most owners" and "one in three" pass, and so does a correct number in a misleading sentence. A person reads the article against the table before it goes out.

For the script, save the report as text with a marker before each page, such as `**p. 9.**`. A sample is in [`../../examples/report-to-article/source-report.md`](../../examples/report-to-article/source-report.md).

## Common mistakes

- Turning a regional or category result into a global claim.
- Treating a product's marketing message as a proven consumer effect.
- Mixing up growth rate, share, percentage points and index values.
- Publishing a full chart or several consecutive pages, which together replace the report.
- Writing a "hook" headline the evidence cannot support.

## Definition of done

- `check_article.py` reports 0 problems, and a person has read the article against the table.
- Every fact maps to a ledger row with a page reference.
- No block-listed source appears anywhere, including image captions.
- The article stays within the public tier when read as a whole.
- Headline, summary, body, captions and call to action use the same numbers and wording.
