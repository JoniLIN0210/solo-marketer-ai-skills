# Approved brand facts

One file holds every fact that may appear in public content. Posts, site pages, profiles and directories all copy from it, so assistants meet the same description everywhere.

Keep it as a CSV. `check_batch.py` reads the `statement`, `source` and `approved` columns.

| Column | Meaning |
|---|---|
| `id` | F1, F2, ... |
| `statement` | The fact in one sentence, with its number, date and scope |
| `source` | The public document it comes from |
| `as_of` | The date the fact was true |
| `approved` | `yes` only when the person responsible has cleared it for public use |
| `notes` | Restrictions, or why it was refused |

Rules:

- Refused facts stay in the file as `no`. Otherwise the same unverified number comes back next month.
- A fact older than its review date goes back to `no` until someone confirms it.
- Client names, prices and anything under NDA are never listed here, not even as `no`.

Filled example: [`../../../examples/geo-publishing/brand-facts.csv`](../../../examples/geo-publishing/brand-facts.csv).
