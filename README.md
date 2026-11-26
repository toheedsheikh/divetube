# DiveTube

A set of scripts I wrote to go through a YouTube channel (I used Starter Story) and turn its videos into a spreadsheet I could actually sort and filter. It scrapes the channel and video metadata, pulls transcripts, runs each transcript through Gemini with a fixed prompt, and flattens the answers into an Excel file.

I built it to find startup ideas that looked realistic for one person to try, instead of watching hundreds of founder interviews.

## How it works

1. `archive/main.py` scrapes channel info and video metadata with yt-dlp and writes Excel files under `data/`.
2. `archive/extract_transcripts.py` fetches transcripts through the TranscriptAPI.com REST API (`src/scrapers/transcript_api_client.py`). There is also a scraper based on `youtube-transcript-api` in `src/scrapers/`.
3. `src/analysis/gemini_batch_processor.py` sends each transcript to Gemini using the prompt in `src/analysis/prompt_template.json` and asks for JSON back. Progress is stored in `data/analysis/analysis_status.json`, so a run can be stopped and resumed. If one key hits its rate limit it moves to the next one.
4. `src/analysis/correct_metadata.py` fixes the publish date and duration in the results using the scraped metadata.
5. `src/analysis/aggregate_results.py` and `aggregate_detailed.py` flatten the JSON into one row per video.

## Running it

```
pip install -r requirements.txt
cp .env.example .env     # then fill in your keys
python -m archive.main @starterstory --max-videos=50
python -m archive.extract_transcripts @starterstory
python -m src.analysis.gemini_batch_processor
python -m src.analysis.correct_metadata
python -m src.analysis.aggregate_results
```

Run everything from the repo root, the scripts use relative paths. `GEMINI_API_KEYS` takes one or more keys separated by commas. `TRANSCRIPT_API_KEY` is only needed for the TranscriptAPI step.

There are a few tests for the batch processor (`pytest`), they don't call any API.

## Limitations

- The scraped data, transcripts and Gemini output are not in this repo, so you have to run the steps yourself to get anything to look at.
- The scripts in `archive/` are the older entry points and still have some leftovers. I never packaged this as a proper CLI.
- The prompt and the batch processor have the channel name (Starter Story) written in. Using another channel means editing both.
- The scoring in the output is whatever Gemini decided from the transcript. I did not check it against anything, so treat it as a rough filter and not as a ranking you can trust.
- The scrapers depend on YouTube's current page structure and yt-dlp, so they can break when either changes.
- Only the batch processor has tests. The scrapers and the aggregation scripts are untested.
