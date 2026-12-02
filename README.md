# DiveTube

What 115 founders on [Starter Story](https://www.youtube.com/@starterstory) said about how they built and grew their businesses, turned into a table you can sort, filter and check.

Starter Story interviews a different founder in every video. They talk about what they built, how long it took, what it cost, how they got customers and how much it makes now. I wanted to find ideas that were realistic for one person to try, without watching hundreds of hours of interviews, so I scraped the channel, pulled the transcripts and turned every video into one row of data.

The dataset is in [`dataset/`](dataset/) and every number in this README comes from [`analysis/findings.py`](analysis/findings.py), so you can rerun it and get the same results.

## What the data says

These are 115 case studies from videos published between March 2023 and January 2026 (120 videos, minus 2 that are not about a single business and 3 businesses that were featured twice). Each finding says how many founders actually gave that number. If a founder did not say something, it is left out, not guessed.

**Almost all of them bootstrapped.** 59 of the 62 founders who talked about funding paid for it themselves, and 16 of those started it as a side project next to a job or college.

![how they funded it](docs/funding.png)

**They are small.** Of the 67 who said how many people work on the business, 28 work alone and 56 have five people or fewer. The solo founders reported a median of $20,000 a month and the teams of two or more $81,650.

**Quick to build, slow to grow.** The median time to build and launch was two weeks (49 founders said), and 34 of the 49 launched within a month. But the revenue they talk about in the video came a median of 18 months after launch (68 said). The first version is fast. The numbers in the title usually took a year or more.

![build time vs time since launch](docs/build_vs_age.png)

**Running costs are small next to revenue.** For the 47 businesses that gave both numbers, the median running cost was 10% of monthly revenue. The 34 founders who stated a profit margin gave a median of 75%. Running costs here are mostly tools, hosting and APIs. They rarely include salaries or ad spend, so read this as "software is cheap to run", not as profit.

![running costs vs revenue](docs/cost_vs_revenue.png)

**Subscriptions win.** 52 of the 91 businesses that described their model charge a subscription. One-time sales (courses, ebooks, lifetime deals) come next with 17.

![business models](docs/models.png)

**Search is still the main channel.** SEO, Google and app store search came up for 28 of the 102 businesses that named a channel, then X/Twitter and building in public (20) and paid ads (16). Reddit, YouTube and influencers each came up about 10 times.

![growth channels](docs/channels.png)

**It is a winners' channel.** 103 of the 109 founders who gave a revenue figure make $10,000 a month or more, and the median is $44,000. Starter Story picks people who made it, so this says what worked for them, not how likely it is to work.

![reported monthly revenue](docs/revenue_spread.png)

## Digging further

The findings above look at one field at a time. These compare fields against each other. The samples are small and the founders picked themselves (or were picked by the channel), so treat these as patterns worth checking, not as causes. The correlations are Spearman rank correlations, from -1 to 1.

**Team size goes with revenue more than anything else** (0.62, 66 businesses). The median is $20K a month for solo founders, $30K for two people, $77K for three to five and $292K for six or more. This probably runs both ways: bigger revenue is also what lets a founder hire.

![revenue by team size](docs/team_vs_revenue.png)

**Building for longer does not mean earning more** (0.03, 48 businesses). A product built in a week is as likely to be making good money as one built over a year.

![build time vs revenue](docs/build_vs_revenue.png)

**Revenue rises with time since launch** (0.36, 67 businesses), which fits "quick to build, slow to grow".

![revenue vs time since launch](docs/revenue_vs_age.png)

**Some channels go with bigger businesses.** Median monthly revenue for businesses that named the channel: Product Hunt or a big launch $110K (13), YouTube $82K (10), X/Twitter $72K (20), personal network or audience $66K (14), paid ads $40K (15), SEO $30K (27), short-form video $30K (13), Reddit $21K (10). Many businesses use more than one channel, so these overlap.

![median revenue by channel](docs/channel_revenue.png)

**Software is the easiest start, not the biggest earner.** Software businesses report a median of $27K a month (73) against $97K for the rest (36): physical products, agencies, services and media.

![types of business](docs/business_types.png)

**Side projects earn less than full-time bootstrapped businesses**: a median of $25K (15) against $50K (39).

![median revenue by group](docs/group_compare.png)

**First revenue can come very fast.** 12 of the 32 founders who said got their first paying customer within a week of starting.

![time to first paying customer](docs/first_revenue.png)

**Selling is an option.** 5 founders sold a business or a portfolio, for $224K to $1M. Most of these were small apps, often sold as a portfolio.

**AI is common but not a revenue edge.** 35 of the businesses are AI products. They report a median of $35K a month against $55K for the rest.

## One- and two-person software businesses

The cases closest to what I was looking for: software built by one or two people, sorted by the monthly revenue they reported. Build time is left blank where the founder did not say.

| Business | What it is | Revenue / month | Team | Build time | Main channel |
|---|---|---|---|---|---|
| [Kaching Bundles (Shopify apps)](https://www.youtube.com/watch?v=vLLBzUZr6-s) | Shopify apps for bundle discounts and upsells | $375,000 | 2 | 2 months | Shopify App Store (reviews + keyword ranking) |
| [Faceless Video](https://www.youtube.com/watch?v=x9TUDb4sLE0) | AI faceless short-video generator, built with Bubble (no-code) | $83,300 | 2 |  | Viral X/Twitter thread + influencer collaborations |
| [Earnifi](https://www.youtube.com/watch?v=u8sW-NhGfXw) | Finds and claims unclaimed Ethereum airdrops for users | $83,300 | 1 | 1 day | Twitter campaigns tagging users with unclaimed amounts |
| [Papermark](https://www.youtube.com/watch?v=F8i0kkrQ8_o) | Open-source DocSend alternative for secure document sharing and data rooms | $75,000 | 2 | 2 days | Open source + building in public on X |
| [Arvow](https://www.youtube.com/watch?v=VZ1XspToV1E) | AI SEO content / blogging SaaS | $70,000 | 2 |  | YouTube (daily videos) |
| [Waitly](https://www.youtube.com/watch?v=a1EXyJlSx9g) | Waitlist and reservation app for restaurants and venues | $40,000 | 1 | 18 months | Apple Search Ads |
| [Bank Statement Converter](https://www.youtube.com/watch?v=EF3uyvHHBfM) | Converts PDF bank statements into Excel/CSV | $40,000 | 1 | 1 week | Organic search (after Google Ads failed) |
| [Portfolio: LinkedIn scraper, StoryShort.ai and others](https://www.youtube.com/watch?v=8BtHk-oNlN0) | Portfolio of cloned SaaS apps (LinkedIn scraping, AI video) | $35,000 | 1 | 2 weeks | Paid ads + SEO + affiliates |
| [Cursor Directory](https://www.youtube.com/watch?v=LWPN-PAhtLA) | Directory of Cursor rules, MCPs and jobs for AI coders | $35,000 | 2 | 1 day | X/Twitter |
| [Pushscroll](https://www.youtube.com/watch?v=ST2ROUFbdvU) | Fitness app that makes you do push-ups to unlock scrolling | $30,000 | 2 | 2 weeks | Organic short-form video (content-first) |
| [Momego](https://www.youtube.com/watch?v=T5zMsTw8GWQ) | Bus and train tracking app covering 160+ cities | $30,000 | 1 |  | App Store optimization (ASO) + local SEO |
| [PropGPT](https://www.youtube.com/watch?v=rCV-TVCnF6Q) | Sports-betting analytics app powered by an ML model | $30,000 | 2 | 5 months | Influencer marketing + organic video |

`python analysis/findings.py --table` prints this table.

## The dataset

`dataset/divetube_grounded.csv` (and the same data nested in `.json`) has one row per video and 16 fields: founder, business, business model, monthly revenue, total revenue, profit, margin, exit price, start cost, monthly running cost, build time, time to first revenue, months since launch, team size, funding and main growth channel. [`dataset/COLUMN_DICTIONARY.md`](dataset/COLUMN_DICTIONARY.md) describes every column and unit.

Each field comes with:

- the value,
- a status: `explicit` (the founder said it), `inferred` (worked out from what they said, for example yearly revenue divided by 12, with a note saying how) or `missing` (not said),
- the exact quote from the video it is based on, and where it was found (transcript, title or description),
- a flag saying a script found that quote in the source text.

All 1,108 quotes were checked this way and all of them matched. [`dataset/COVERAGE.md`](dataset/COVERAGE.md) shows how many values per field are explicit, inferred or missing.

![how many founders gave each field](docs/coverage.png)

Before computing anything, filter on `is_case_study` and count each `duplicate_business` once. `findings.py` does both.

The full transcripts are not included, since they are Starter Story's content. The quotes in the dataset are short excerpts.

## Why there are two passes

My first version sent each transcript to Gemini with a long prompt (`src/analysis/prompt_template.json`) asking for about 80 fields, scores and verdicts. When I started analysing the results, too much of it could not be trusted: 51 videos had a start cost of exactly $0, which turned out to be Gemini filling in gaps rather than anything the founder said, and fields like business model came back empty for every video.

So I rebuilt the table with fewer fields and one rule: no number without a quote. I went through every video with Claude, recording the supporting quote for each value and leaving anything that was not said as missing. A script then checks every quote against the transcript, so nothing in the table rests on the model's word alone.

The scrapers and the Gemini step are still in the repo. The scrapers are how the videos and transcripts were collected, and the Gemini step is still useful for a quick first pass over a new channel, as long as its numbers are checked.

## How the data was collected

```
src/scrapers/    channel and video metadata (yt-dlp), transcripts (TranscriptAPI.com or youtube-transcript-api)
src/analysis/    Gemini batch analysis with resumable progress and key rotation, plus the scripts that flatten its output
src/storage/     Excel export
archive/         the original entry points (scraping and transcript download)
analysis/        findings.py, the numbers and charts in this README
dataset/         the grounded table
```

To run the pipeline on a channel yourself:

```
pip install -r requirements.txt
cp .env.example .env     # GEMINI_API_KEYS (comma separated) and TRANSCRIPT_API_KEY
python -m archive.main @starterstory --max-videos=50
python -m archive.extract_transcripts @starterstory
python -m src.analysis.gemini_batch_processor
python -m src.analysis.correct_metadata
python -m src.analysis.aggregate_results
```

Scraped data and Gemini output go to `data/`, which is not committed. `gemini-2.5-flash` is the default model and can be changed with `GEMINI_MODEL`. The batch processor tests run offline (`pytest`).

## Limitations

- One channel, and it only features founders who succeeded. Nothing here tells you the odds of success.
- Revenue and costs are what founders said on camera, on a channel that promotes them. Some figures are a peak month rather than a typical one; the `note` column says so when the video does.
- Many fields are missing for most videos (start cost is stated for only 22 businesses, time to first revenue for 32), so the medians above rest on small numbers.
- Categories, the one-line `what` summaries and the grouping of channels and business models into the buckets in the charts are my own judgement and are not quote-checked.
- The scrapers depend on YouTube and yt-dlp and can break when either changes. The prompt and batch processor have the channel name written in.
