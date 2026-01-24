import pandas as pd
import json
import os
import math

# Paths
SOURCE_EXCEL = 'data/videos/Starter Story_videos.xlsx'
ANALYSIS_JSON = 'data/analysis/analysis_results.json'
OUTPUT_JSON = 'data/analysis/analysis_results_corrected.json'

def correct_metadata():
    print(f"Loading source metadata from {SOURCE_EXCEL}...")
    df = pd.read_excel(SOURCE_EXCEL)
    
    # Create lookup dict for speed
    # We need Video ID mapped to Upload Date and Duration Seconds
    # Ensure Duration Seconds is numeric
    df['Duration Seconds'] = pd.to_numeric(df['Duration Seconds'], errors='coerce').fillna(0)
    
    # Create a dictionary for lookup: {video_id: row_data}
    lookup = df.set_index('Video ID')[['Upload Date', 'Duration Seconds']].to_dict(orient='index')
    
    print(f"Loading analysis results from {ANALYSIS_JSON}...")
    with open(ANALYSIS_JSON, 'r', encoding='utf-8') as f:
        analysis_data = json.load(f)
        
    print("Correcting metadata fields...")
    corrected_count = 0
    missing_lookup_count = 0
    
    for item in analysis_data:
        vid_id = item.get('video_id')
        if vid_id in lookup:
            source_row = lookup[vid_id]
            
            # 1. Correct Publish Date
            # Ensure it's a string YYYY-MM-DD if likely a Timestamp
            raw_date = source_row['Upload Date']
            if isinstance(raw_date, pd.Timestamp):
                publish_date = raw_date.strftime('%Y-%m-%d')
            else:
                publish_date = str(raw_date) if pd.notna(raw_date) else ""
            
            # 2. Correct Duration
            # Convert seconds to minutes
            duration_sec = source_row['Duration Seconds']
            duration_min = round(duration_sec / 60, 1)
            
            # Apply updates
            if 'analysis' in item and 'video_metadata' in item['analysis']:
                item['analysis']['video_metadata']['publish_date'] = publish_date
                item['analysis']['video_metadata']['video_duration_minutes'] = duration_min
                corrected_count += 1
        else:
            print(f"Warning: Video ID {vid_id} not found in source Excel.")
            missing_lookup_count += 1
            
    print(f"Corrected {corrected_count} records.")
    if missing_lookup_count > 0:
        print(f"Skipped {missing_lookup_count} records due to missing source data.")
        
    print(f"Saving corrected JSON to {OUTPUT_JSON}...")
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(analysis_data, f, indent=2, ensure_ascii=False)
    print("Done!")

if __name__ == "__main__":
    correct_metadata()
