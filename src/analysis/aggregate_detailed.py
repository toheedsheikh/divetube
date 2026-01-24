import pandas as pd
import json
import os
from datetime import datetime

# Paths
ANALYSIS_FILE = 'data/analysis/analysis_results_corrected.json'
OUTPUT_FILE = 'data/detailed_analysis_master.xlsx'

def flatten_json(y):
    out = {}

    def flatten(x, name=''):
        if type(x) is dict:
            for a in x:
                flatten(x[a], name + a + '.')
        elif type(x) is list:
            # For lists of strings, join them with newlines for Excel readability
            if len(x) > 0 and isinstance(x[0], str):
                out[name[:-1]] = '\n'.join(x)
            # For lists of dicts or mixed, convert to string representation
            else:
                out[name[:-1]] = str(x)
        else:
            out[name[:-1]] = x

    flatten(y)
    return out

def aggregate_detailed():
    print(f"Loading analysis results from {ANALYSIS_FILE}...")
    with open(ANALYSIS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Flattening {len(data)} records...")
    flattened_rows = []
    
    for item in data:
        # We start flattening from the root item, which contains 'video_id' and 'analysis'
        # We want 'analysis' fields to be at the top level effectively
        
        # Base dict with video_id to ensure it's first
        row_base = {'video_id': item.get('video_id')}
        
        # Flatten the 'analysis' part
        analysis_part = item.get('analysis', {})
        if analysis_part:
            flat_analysis = flatten_json(analysis_part)
            row_base.update(flat_analysis)
            
        flattened_rows.append(row_base)
        
    df = pd.DataFrame(flattened_rows)
    
    # Sort by publish date
    # Column likely named: 'video_metadata.publish_date'
    sort_col = 'video_metadata.publish_date'
    if sort_col in df.columns:
        print(f"Sorting by {sort_col} (Descending)...")
        # Convert to datetime for correct sorting, coerce errors to NaT
        df['temp_sort_date'] = pd.to_datetime(df[sort_col], errors='coerce')
        df = df.sort_values(by='temp_sort_date', ascending=False)
        df = df.drop(columns=['temp_sort_date'])
    else:
        print(f"Warning: Sort column '{sort_col}' not found!")

    # Save
    print(f"Saving fully detailed dataset to {OUTPUT_FILE}...")
    df.to_excel(OUTPUT_FILE, index=False)
    print("Done!")

if __name__ == "__main__":
    aggregate_detailed()
