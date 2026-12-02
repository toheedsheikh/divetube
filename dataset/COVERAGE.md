# Coverage summary

120 videos. Counts of each status per field in the new grounded table. Every non-missing value has at least one quote, and code confirmed every quote appears verbatim (after normalising case and punctuation) in the transcript, title or description: 1108 quotes, 0 failures.

| field | explicit | inferred | missing |
|---|---|---|---|
| founder | 115 | 5 | 0 |
| business | 113 | 5 | 2 |
| model | 79 | 15 | 26 |
| rev | 77 | 35 | 8 |
| rev_total | 22 | 4 | 94 |
| profit | 2 | 5 | 113 |
| margin | 28 | 6 | 86 |
| exit | 3 | 2 | 115 |
| start | 18 | 7 | 95 |
| mcost | 14 | 34 | 72 |
| build | 45 | 5 | 70 |
| ftr | 21 | 12 | 87 |
| age | 51 | 18 | 51 |
| team | 43 | 26 | 51 |
| funding | 43 | 22 | 55 |
| channel | 90 | 15 | 15 |

## Old Gemini analysis on the comparable fields

Old "explicit" is Gemini's own label and was never quote-checked. "old value = 0" counts the "Cost ~$0 / Time ~0" problem.

| field | old explicit | old inferred | old value = 0 | new explicit | new inferred | new missing |
|---|---|---|---|---|---|---|
| start | 33 | 86 | 51 | 18 | 7 | 95 |
| mcost | 54 | 51 | 9 | 14 | 34 | 72 |
| build | 87 | 33 | 2 | 45 | 5 | 70 |
| ftr | 33 | 86 | 8 | 21 | 12 | 87 |

The old analysis has no business-model field at all (shows as N/A everywhere). The new table has `model` filled for 94 of 120.
