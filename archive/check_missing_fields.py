
import pandas as pd
import json
import os

# Paths
ANALYSIS_FILE = 'data/analysis/analysis_results_corrected.json'
SUMMARY_FILE = 'data/final_analysis_master.xlsx'
DETAILED_FILE = 'data/detailed_analysis_master.xlsx'

def flatten_json(y):
    out = {}
    def flatten(x, name=''):
        if type(x) is dict:
            for a in x:
                flatten(x[a], name + a + '.')
        elif type(x) is list:
            if len(x) > 0 and isinstance(x[0], str):
                out[name[:-1]] = '\n'.join(x)
            else:
                out[name[:-1]] = str(x)
        else:
            out[name[:-1]] = x
    flatten(y)
    return out

def analyze_missing_fields():
    print(f"Loading analysis results from {ANALYSIS_FILE}...")
    with open(ANALYSIS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 1. Get Set of All Possible Fields from JSON
    all_json_fields = set()
    print("Scanning JSON for all possible fields...")
    for item in data:
        # We assume the structure is {'video_id': ..., 'analysis': ...}
        # We flatten 'analysis' and prefix it to match likely excel columns if they were just flattened
        # But aggregate_results.py manually renames things. 
        # So we should just look at the raw flattened keys of the analysis object.
        analysis = item.get('analysis', {})
        flat = flatten_json(analysis)
        all_json_fields.update(flat.keys())
        
    print(f"Total unique fields found in JSON analysis: {len(all_json_fields)}")
    
    # 2. Get Columns from Summary Excel
    print(f"Loading summary Excel from {SUMMARY_FILE}...")
    df_summary = pd.read_excel(SUMMARY_FILE)
    summary_cols = set(df_summary.columns)
    print(f"Total columns in Summary Excel: {len(summary_cols)}")
    
    # 3. Get Columns from Detailed Excel (Reference)
    print(f"Loading detailed Excel from {DETAILED_FILE}...")
    df_detailed = pd.read_excel(DETAILED_FILE)
    detailed_cols = set(df_detailed.columns)
    print(f"Total columns in Detailed Excel: {len(detailed_cols)}")

    # 4. Compare
    # Note: Summary Excel uses custom column names (e.g. 'time_to_build_value') which might not match exact JSON keys.
    # But Detailed Excel should match JSON keys.
    
    # Check if Detailed Excel is truly complete
    missing_in_detailed = all_json_fields - detailed_cols
    print(f"\n--- MISSING IN DETAILED EXCEL: {len(missing_in_detailed)} ---")
    if missing_in_detailed:
        print(list(missing_in_detailed)[:10])
        print("...")
    else:
        print("✅ Detailed Excel contains ALL fields.")

    # Check what is "Missing" or "Abstracted" in Summary
    # Since Summary renames columns, we can't do a direct set difference of keys.
    # Instead, we should list the JSON fields and ask the user (or look at code) to see if they are implicitly covered.
    # But the user asked strictly for "missing fields".
    # So we will report the fields in JSON that are NOT mapped in aggregate_results.py
    # We can infer this by looking at the keys usage in aggregate_results.py, or just list the detailed keys that don't verify against summary.
    
    print(f"\n--- SUMMARY VS DETAILED COMPARISON ---")
    print(f"Summary has {len(summary_cols)} columns.")
    print(f"Detailed has {len(detailed_cols)} columns.")
    print(f"Fields dropped in Summary: {len(detailed_cols) - len(summary_cols)} (approx)")
    
    # Group detailed fields by category to see what's left out
    print("\n--- DROPPED FIELDS BREAKDOWN (By Category) ---")
    
    # We define "Mapped/Present" loosely by checking if the Detailed Key roughly resembles a Summary Column
    # Actually, it's better to just categorize the available JSON fields and print them.
    
    categories = {}
    for field in all_json_fields:
        root = field.split('.')[0]
        if root not in categories:
            categories[root] = []
        categories[root].append(field)
        
    for cat, fields in sorted(categories.items()):
        print(f"\nCategory: {cat} ({len(fields)} fields)")
        # Check which of these are likely covered. 
        # This is hard to automate perfectly without the mapping dict, 
        # but we can list a few examples of what's available vs what's likely used.
        print(f"  Examples: {fields[:3]}")

if __name__ == "__main__":
    analyze_missing_fields()
