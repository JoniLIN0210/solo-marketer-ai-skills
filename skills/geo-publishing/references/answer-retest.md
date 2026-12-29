# Measuring AI answers

"We show up in AI now" is not a measurement. Ask the same questions, in the same words, to the same assistants, and count.

## Set up once

- **Five to ten questions.** At least half should be category questions that do not name the brand. Brand questions flatter the result, because the assistant has been handed the name.
- **Two to four assistants**, chosen because your buyers use them.
- **A fresh conversation for each question**, signed out or with memory off. Otherwise the assistant remembers you.
- Save the full answer, not only the score. Someone will question the score later.

## Record

One row per question, per assistant, per round. Filled example: [`../../../examples/geo-publishing/answers.csv`](../../../examples/geo-publishing/answers.csv).

| Column | Values |
|---|---|
| `round`, `date`, `assistant` | As text |
| `question_id`, `question_type` | `brand` or `category` |
| `mentioned` | yes / no |
| `correct` | yes / partly / no. "Partly" counts as not correct |
| `own_source` | yes / no: the answer cites content you control |
| `wrong_claim`, `claim_source` | The claim in a few words, and the page it comes from |

## Read the scorecard

| Rate | Formula | If it is low |
|---|---|---|
| Mention | answers naming the brand ÷ answers | Foundations and category questions |
| Accuracy | correct ÷ answers naming the brand | [`fix-wrong-answers.md`](fix-wrong-answers.md) |
| Own-source | answers citing your content ÷ answers naming the brand | [`post-format.md`](post-format.md) |

With five questions and three assistants, one answer moves a rate by at least seven points. Report the counts next to the percentages, and do not call a one-answer change a trend.

A rise after publishing does not prove that publishing caused it. Note anything else that happened between rounds: a launch, press coverage, a model update.
