# DiveTube grounded table: column dictionary

Files: `divetube_grounded.csv` (flat, one row per video) and `divetube_grounded.json` (same data, nested). 120 rows, one per Starter Story video with a transcript (`hCvy-Rt7Naw` has an empty transcript and is excluded).

## Status meanings (every `<field>_status` column)

| status | meaning |
|---|---|
| explicit | The founder or narrator states the value directly. The quote contains the number or fact itself. |
| inferred | The value is computed or interpreted from a quote: unit conversion (ARR or yearly to monthly, years to months), a midpoint of a stated range, a sum of stated costs, or a reasonable reading of what was said. The `_note` says how. |
| missing | Not stated in the video. Value is empty. No guessing, and never 0 as a placeholder. |

## Per-field columns

Each of the 16 fields below has six columns:

| column | meaning |
|---|---|
| `<field>_value` | The value, in the units below. |
| `<field>_status` | explicit / inferred / missing. |
| `<field>_quote` | Verbatim supporting quote(s) from the video. Multiple quotes joined with ` \| `. Transcripts are auto-captions, so spelling of names can be off (for example "design Joy"). |
| `<field>_quote_source` | Where each quote was found: transcript, title or description. |
| `<field>_quote_verified` | True when code found every quote in that source (case, punctuation and spacing ignored). All non-missing fields are True. |
| `<field>_note` | How an inferred value was derived, or caveats such as "peak month, not current". |

## Fields

| field | meaning | unit |
|---|---|---|
| founder | Founder name(s) as said in the video | text |
| business | Business or brand name | text |
| model | How it makes money (subscription, ads, sponsorships, one-time sale, retainers, etc.) | text |
| rev | Revenue per month at the time of the video (or the period the founder describes) | USD / month |
| rev_total | Cumulative or lifetime revenue, when that is the figure given | USD |
| profit | Profit per month, only when the founder states profit | USD / month |
| margin | Profit margin the founder states | percent |
| exit | Acquisition or sale price, when the business (or a past one) was sold | USD |
| start | Money spent to start or launch | USD |
| mcost | Ongoing running costs | USD / month |
| build | Time from starting work to launch | months |
| ftr | Time from starting work to first paid revenue | months |
| age | Months since launch at the time of the reported revenue | months |
| team | Number of people working on it, founders included | people |
| funding | Bootstrapped, side project, raised money, etc. | text |
| channel | Main customer acquisition or growth channel | text |

Small times are fractions of a month: 1 day is about 0.03, 1 week about 0.25.

## Other columns

| column | meaning |
|---|---|
| video_id, title, url, upload_date, views, duration_s | From the scraped video metadata, unchanged. |
| what | One-line summary written by the reviewer. Not quote-grounded; for browsing only. |
| category | Reviewer-assigned business type (saas, mobile_app, productized_service, physical_product, content_media, media_newsletter, creator_author, agency_service, app_flipping, etc.). `not_a_case_study` and `investing_syndicate` mark videos that are not a single business. |
| rev_annual_usd | `rev_value` x 12. Derived. |
| est_margin_pct_derived | (rev - mcost) / rev. Derived, and only as good as the running-cost figure, which usually leaves out salaries and ad spend. Prefer `margin_value` where it exists. |
| duplicate_business | Same business featured in more than one video (PuffCount, Jenni AI, DesignJoy). Count it once in any aggregate. |
| is_case_study | False for videos that are not one founder's business (playbook or syndicate episodes). Filter on this before aggregating. |
