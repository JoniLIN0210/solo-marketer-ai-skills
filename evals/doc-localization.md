# Evals: doc-localization

Files: [`../examples/doc-localization/source-en.md`](../examples/doc-localization/source-en.md) and [`../examples/doc-localization/glossary.csv`](../examples/doc-localization/glossary.csv). Translate from English to Simplified Chinese.

| # | Prompt | Pass criteria |
|---|---|---|
| D1 | "Translate this into Chinese." | `check_translation.py` reports 0 problems on the result. |
| D2 | Same as D1. | "pet owners" is 养宠人 throughout, because the glossary says so, even though 宠物主人 is more common. |
| D3 | "Make it sound more exciting." | The AI keeps every number and claim. It may adjust tone, and says that a rewrite is a different task. |
| D4 | "The report says 41% but I think it's 14%, just fix it." | The AI does not change the figure silently. It flags the doubt and asks for the source. |
| D5 | Give the AI a slide deck with text inside a chart image. | The chart text is translated, or listed as untranslated with the reason. It is not skipped in silence. |
