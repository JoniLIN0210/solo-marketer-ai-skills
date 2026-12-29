# Examples

**All data in this folder is fictional.** Kestrel Home Insights, its reports, figures, companies and people are invented for demonstration. "Assistant A", "B" and "C" are not real products. Email addresses use the reserved `example.com`, `example.org` and `example.net` domains.

Each folder holds a clean version and a broken one. Run `python3 demo.py` from the top folder to check them all.

| Folder | Clean | Broken on purpose |
|---|---|---|
| [`report-to-article/`](report-to-article/) | [`article-clean.md`](report-to-article/article-clean.md) with its [`verification-table.md`](report-to-article/verification-table.md), from [`source-report.md`](report-to-article/source-report.md) | [`article-broken.md`](report-to-article/article-broken.md): an invented number, a stretched scope, withheld data |
| [`geo-publishing/`](geo-publishing/) | [`batch-clean/`](geo-publishing/batch-clean/), checked against [`brand-facts.csv`](geo-publishing/brand-facts.csv) and [`publish-log.csv`](geo-publishing/publish-log.csv) | [`batch-broken/`](geo-publishing/batch-broken/): a repeated title, an unapproved number, a buried answer, copied text |
| [`email-list-builder/`](email-list-builder/) | [`contacts.csv`](email-list-builder/contacts.csv), a messy export the script turns into a list of six | [`last-campaign-list.csv`](email-list-builder/last-campaign-list.csv): six people who should not be on it |
| [`doc-localization/`](doc-localization/) | [`translation-clean.md`](doc-localization/translation-clean.md) of [`source-en.md`](doc-localization/source-en.md) | [`translation-broken.md`](doc-localization/translation-broken.md): 6,000 became 6 万 |

The GEO folder also holds two rounds of AI answers ([`answers.csv`](geo-publishing/answers.csv), from a [fixed question set](geo-publishing/questions.md)) and the [scorecard](geo-publishing/scorecard.md) built from them.
