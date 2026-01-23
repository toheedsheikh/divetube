import pandas as pd
import json
from pathlib import Path
import re

xlsx_path = Path("data/videos/Starter Story_videos.xlsx")
jsonl_path = Path("data/videos/Starter Story_transcripts_partial.jsonl")
log_path = Path("logs/output.txt") # checking the path user mentioned

def analyze_order():
    print(f"--- Analyzing Order ---")
    
    # 1. Excel IDs (Source of Truth)
    try:
        df_videos = pd.read_excel(xlsx_path, sheet_name='Videos')
        xlsx_ids = df_videos['Video ID'].astype(str).str.strip().tolist()
        print(f"Excel (Target Order): {len(xlsx_ids)} IDs")
    except Exception as e:
        print(f"Error reading Excel: {e}")
        return

    # 2. JSONL IDs (Actual Execution)
    jsonl_ids = []
    if jsonl_path.exists():
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    try:
                        data = json.loads(line)
                        if 'Video ID' in data:
                            jsonl_ids.append(str(data['Video ID']).strip())
                    except:
                        pass
        print(f"JSONL (Actual Order): {len(jsonl_ids)} IDs")
    else:
        print("JSONL file not found.")
        return

    # 3. Compare Order
    # Check if JSONL strictly follows Excel order (ignoring missing ones for a moment)
    print("\n[Order Analysis]")
    
    # create a map of ID -> Index in Excel
    xlsx_id_map = {vid: i for i, vid in enumerate(xlsx_ids)}
    
    last_idx = -1
    out_of_order = []
    
    for i, vid in enumerate(jsonl_ids):
        if vid in xlsx_id_map:
            current_idx = xlsx_id_map[vid]
            if current_idx < last_idx:
                out_of_order.append((i, vid, current_idx, last_idx))
            last_idx = current_idx
        else:
             print(f"Warning: Video {vid} in JSONL not found in Excel!")

    if not out_of_order:
        print("✅ The JSONL file follows the order of the Excel file (monotonically increasing indices).")
    else:
        print("❌ Order mismatch detected in JSONL:")
        for idx_in_jsonl, vid, excel_idx, prev_excel_idx in out_of_order[:10]:
            print(f"  - Position {idx_in_jsonl} in JSONL: {vid} (Excel Index {excel_idx}) came after Excel Index {prev_excel_idx}")
        if len(out_of_order) > 10:
            print(f"  ... and {len(out_of_order)-10} more.")

    # Check for duplicates in JSONL
    if len(jsonl_ids) != len(set(jsonl_ids)):
        print("\n❌ Duplicates found in JSONL IDs!")
        from collections import Counter
        c = Counter(jsonl_ids)
        for vid, count in c.items():
            if count > 1:
                print(f"  - {vid}: {count} times")
    else:
        print("\n✅ No duplicates found in JSONL IDs.")

def analyze_logs():
    print(f"\n--- Analyzing Logs ---")
    if not log_path.exists():
        print(f"Log file {log_path} not found. Checking current directory for other logs...")
        # Fallback to local debug_output.txt if exists
        alt_log = Path("debug_output.txt")
        if alt_log.exists():
             print(f"Using {alt_log} instead.")
             _parse_log(alt_log)
        else:
            print("No log files found to analyze.")
        return
    
    _parse_log(log_path)

def _parse_log(path):
    print(f"Parsing {path}...")
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Look for "Fetching transcript for..." or "Success!" lines
    # Pattern to capture timestamp, status, and video ID if possible
    
    # We want to see if we fetched 1-85 again.
    # IDs usually appear in "Fetching transcript for ID from API..."
    
    fetches = re.findall(r"Fetching transcript for ([\w-]+) from API", content)
    successes = re.findall(r"Success! (\d+) words", content)
    skips = re.findall(r"Skipping ([\w-]+) \(Already exists\)", content)
    
    print(f"Total API Fetches Attempts in Log: {len(fetches)}")
    print(f"Total Successes Recorded in Log: {len(successes)}")
    print(f"Total Skips Recorded in Log: {len(skips)}")
    
    # Check specific range 1-85 vs fetches
    # We need to know which IDs correspond to 1-85.
    try:
        df_videos = pd.read_excel(xlsx_path, sheet_name='Videos')
        xlsx_ids = df_videos['Video ID'].astype(str).str.strip().tolist()
        first_85 = set(xlsx_ids[:85])
        
        # Check if any fetched ID is in first 85
        refetched = [vid for vid in fetches if vid in first_85]
        
        print(f"\nAnalysis of re-fetches (IDs 1-85):")
        if refetched:
            print(f"⚠️  Found {len(refetched)} videos from the first 85 being fetched in the logs:")
            print(f"  Examples: {refetched[:5]}")
            print("  Possible reasons: JSONL file was empty/corrupted at start of run, or 'existing_ids' logic failed.")
        else:
            print("✅ No videos from the first 85 were fetched in this log.")
            
    except Exception as e:
        print(f"Could not verify re-fetches: {e}")

if __name__ == "__main__":
    analyze_order()
    analyze_logs()
