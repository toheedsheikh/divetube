import json
import logging
from collections import defaultdict, Counter
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

DATA_PATH = Path(r"c:\Users\user\PROJECTS\DiveTube\data\analysis\analysis_results_corrected.json")

def load_data():
    if not DATA_PATH.exists():
        logger.error(f"File not found: {DATA_PATH}")
        return []
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def is_mission_critical(path):
    # key fields we really care about
    critical_paths = [
        "analysis.video_metadata.video_title",
        "analysis.idea_classification.idea_category",
        "analysis.cost_and_infrastructure.investment_cost_usd.min.value",
        "analysis.execution_and_process.time_requirement_to_build.value",
        "analysis.financial_quality.reported_revenue"
    ]
    return path in critical_paths

def check_value(key_path, value, issues):
    """
    Check for specific data issues based on the key path and value.
    """
    
    # 1. Null / Empty checks
    if value is None:
        issues["missing_values"][key_path] += 1
        return
        
    if isinstance(value, str):
        cleaned = value.strip().lower()
        if not cleaned:
            issues["empty_strings"][key_path] += 1
        elif cleaned in ["n/a", "unknown", "none", "not disclosed", "not mentioned"]:
            issues["placeholder_values"][key_path] += 1
            
    # 2. Key-specific Logic
    
    # Costs & Numbers
    if "cost_and_infrastructure" in key_path and "value" in key_path:
        if isinstance(value, (int, float)) and value < 0:
            issues["unrealistic_negative"][key_path] += 1
            
    # Scores
    if "_score" in key_path:
        if isinstance(value, (int, float)):
            if value < 0 or value > 10:
                issues["score_out_of_range"][key_path] += 1
                
    # Dates
    if "publish_date" in key_path and isinstance(value, str):
        try:
            date_obj = datetime.strptime(value, "%Y-%m-%d")
            if date_obj > datetime.now():
                issues["future_dates"][key_path] += 1
        except ValueError:
            issues["bad_date_format"][key_path] += 1

def categorize_revenue(value):
    if not isinstance(value, str): return "Valid Number (Maybe)"
    val = value.lower().strip()
    if val in ["not disclosed", "unknown", "n/a"]: return "Not Disclosed"
    if "$" in val or any(c.isdigit() for c in val): return "Valid-ish String"
    return "Other"

def audit_json(data):
    issues = {
        "missing_values": Counter(),
        "empty_strings": Counter(),
        "placeholder_values": Counter(),
        "unrealistic_negative": Counter(),
        "score_out_of_range": Counter(),
        "future_dates": Counter(),
        "bad_date_format": Counter()
    }
    
    total_records = len(data)
    
    def traverse(obj, current_path=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                new_path = f"{current_path}.{k}" if current_path else k
                traverse(v, new_path)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                # Don't create unique paths for list indices, just use []
                # new_path = f"{current_path}[{i}]" 
                new_path = f"{current_path}[]"
                traverse(item, new_path)
        else:
            # It's a leaf value
            check_value(current_path, obj, issues)

    print(f"Auditing {total_records} records...\n")
    
    for record in data:
        traverse(record)
        
    # --- REPORT ---
    print("="*60)
    print("DATA QUALITY REPORT")
    print("="*60)
    
    # 0. Identify SPECIFIC BROKEN RECORDS
    print(f"\n[ACTION REQUIRED] Records with Critical Missing Data:")
    for record in data:
        vid = record.get('video_id', 'UNKNOWN')
        analysis = record.get('analysis', {})
        
        # Check Cost
        try:
            curr = analysis['cost_and_infrastructure']['ongoing_monthly_cost_usd']['value']
            if curr is None or (isinstance(curr, str) and curr.lower() in ['unknown', 'n/a', 'not disclosed']):
                print(f"  - {vid}: Missing Monthly Cost")
        except: pass
        
        # Check Revenue
        try:
            rev = analysis['financial_quality']['reported_revenue']
            if rev is None or (isinstance(rev, str) and rev.lower() in ['unknown', 'n/a', 'not disclosed']):
                print(f"  - {vid}: Missing Revenue")
        except: pass
        
        # Check Build Time
        try:
            bt = analysis['execution_and_process']['time_requirement_to_build']['value']
            if bt is None or (isinstance(bt, str) and bt.lower() in ['unknown', 'n/a', 'not disclosed']):
                print(f"  - {vid}: Missing Build Time")
        except: pass

    # 1. Missing / Null
    if issues["missing_values"]:
        print(f"\n[CRITICAL] Missing Values (None/Null):")
        for k, v in issues["missing_values"].most_common(10):
            print(f"  - {k}: {v} records ({v/total_records:.1%})")
            
    # 2. Placeholders
    if issues["placeholder_values"]:
        print(f"\n[WARNING] Placeholder Values ('N/A', 'Unknown', 'not disclosed'):")
        for k, v in issues["placeholder_values"].most_common(20):
             print(f"  - {k}: {v} records ({v/total_records:.1%})")

    # 3. Scores Check
    if issues["score_out_of_range"]:
        print(f"\n[ERROR] Scores Out of Range (0-10):")
        for k, v in issues["score_out_of_range"].items():
            print(f"  - {k}: {v} records")
            
    # 4. Revenue Check Specifics
    print(f"\n[INFO] Specific Field Checks:")
    
    # Check Idea Category distribution
    categories = Counter()
    revenue_types = Counter()
    
    for r in data:
        try:
            cat = r['analysis']['idea_classification']['idea_category']
            categories[cat] += 1
        except: pass
        
        try:
            rev = r['analysis']['financial_quality']['reported_revenue']
            revenue_types[categorize_revenue(rev)] += 1
        except: pass

    print("\n  Idea Categories:")
    for k, v in categories.most_common():
        print(f"    - {k}: {v}")
        
    print("\n  Revenue Data Quality:")
    for k, v in revenue_types.most_common():
        print(f"    - {k}: {v}")

    print("\nDone.")

if __name__ == "__main__":
    data = load_data()
    if data:
        audit_json(data)
