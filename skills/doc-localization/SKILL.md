---
name: doc-localization
description: Translate slide decks, Word documents, spreadsheets and recurring reports between languages while keeping the structure, numbers, terminology and layout intact. Use for monthly report translations, bilingual documents, deck localisation and database or spreadsheet translation. Do not use for creative copywriting where a rewrite is wanted.
---

# Document localisation

Goal: a translated file that says exactly what the original says, uses the agreed terms, and opens and looks right.

## Order of authority

1. The user's request in this task.
2. The project glossary, previous translations in the same series and fixed product or report names.
3. The rules in this skill.
4. General translation judgment.

## Hard rules

- Translation is not rewriting. Keep the original's structure, numbers, units, ranges, chart labels and the link between text and images.
- Numbers survive unit changes. 6,000 is 6,000 or 0.6 万, never 6 万.
- The glossary wins. Any deliberate departure from it is listed in the delivery notes.
- Names with no settled translation (brands, products, legal names) stay in the original language; explain them on first use if needed.
- Text inside images, charts and tables is in scope unless the user says otherwise. "It could not be extracted" is not a reason to skip it.
- Open or render the finished file and inspect every page. A translated file that was saved successfully may still be broken.
- Flag source errors (typos, impossible values) with a note. Do not silently correct them.

## Workflow

1. **Gather references.** Glossary ([`references/glossary-template.csv`](references/glossary-template.csv)), earlier files in the same series, fixed names.
2. **Inventory the file.** Pages or slides, text boxes, tables, charts, images with text, notes, headers and footers.
3. **Translate.** Use the glossary first. Write the way a professional in the target market writes, without expanding the meaning.
4. **Rebuild the layout.** Languages differ in length; adjust line breaks, font size and spacing instead of only swapping strings. For bilingual documents, keep paragraphs paired one-to-one.
5. **Check the text.** Export source and translation as text and run the script below. Fix every problem and run it again.
6. **Check the file.** Open it and work through [`references/layout-checks.md`](references/layout-checks.md).
7. **Deliver.** The translated file plus a short note: glossary departures, flagged source issues, anything left untranslated on purpose.

## The script

[`scripts/check_translation.py`](scripts/check_translation.py) compares the two texts paragraph by paragraph. Python 3.9+, no extra packages.

```bash
python3 scripts/check_translation.py --source source.md --target translation.md --glossary glossary.csv
```

It stops on missing paragraphs, changed numbers (including 万 and 亿), glossary terms that were ignored or replaced with a wording you ruled out, and paragraphs left in the source language. It understands Chinese units because English to Chinese is where numbers break most often.

It cannot tell whether the translation reads well. A person who works in the target language does that.

## Definition of done

- `check_translation.py` reports 0 problems.
- Every page has been opened and checked against the layout list.
- The delivery note lists glossary departures, source errors and anything left untranslated on purpose.

## Spreadsheets and databases

- Translate headers and categorical values; keep IDs, URLs and free-text brand fields in the original unless asked.
- Split multi-value cells on their separators, translate each token, and rejoin consistently.
- Preserve formulas: read values without overwriting formula cells.
