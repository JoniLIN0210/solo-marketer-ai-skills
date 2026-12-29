# Publishing log

Keep the log as a CSV so `check_batch.py` can compare new titles with it. Filled example: [`../../../examples/geo-publishing/publish-log.csv`](../../../examples/geo-publishing/publish-log.csv).

| Column | Meaning |
|---|---|
| `batch`, `platform`, `title`, `question_type` | What was posted, and where |
| `source` | The approved document behind it |
| `status` | draft / submitted / under review / published / rejected |
| `checked_on` | The day the status was read from the platform's own management page |
| `link` | Public link, required for "published" |

## Reconcile after each batch

- Planned = published + submitted + under review + rejected + draft. If the numbers do not match, find the missing post before starting the next batch.
- Write down why a post was rejected. Two rejections for the same reason become a rule in this skill.
