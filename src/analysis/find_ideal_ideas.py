import pandas as pd
import numpy as np
import re
import os

# --- CONFIGURATION ---
INPUT_FILE = r'c:\Users\user\PROJECTS\DiveTube\data\detailed_analysis_master.xlsx'
OUTPUT_REPORT = r'c:\Users\user\PROJECTS\DiveTube\data\analysis\personalized_ideas_report.md'

MAX_INVESTMENT = 100
MAX_MONTHS_TO_REVENUE = 6
PREFERRED_CATEGORIES = ['saas', 'tool', 'mobile_app', 'micro-saas', 'web_app', 'chrome_extension']

# --- HELPER FUNCTIONS ---
def parse_currency(val):
    if pd.isna(val): return np.nan
    val = str(val).lower().replace(',', '').replace('$', '').strip()
    matches = re.findall(r"[\d\.]+", val)
    if not matches: return np.nan
    num_str = matches[0]
    if num_str == '.' or not num_str: return np.nan
    try:
        num = float(num_str)
    except ValueError:
        return np.nan
    if 'k' in val: return num * 1000
    if 'm' in val: return num * 1000000
    return num

def parse_months(val, unit):
    if pd.isna(val): return np.nan
    try:
        val = float(val)
    except:
        return np.nan
    
    unit = str(unit).lower()
    if 'week' in unit: return val / 4.3
    if 'day' in unit: return val / 30
    if 'year' in unit: return val * 12
    return val # assume months if unspecified or 'month'

# --- MAIN EXECUTION ---
def main():
    print("Loading data...")
    df = pd.read_excel(INPUT_FILE)
    
    # 1. Clean Investment
    col_inv = 'cost_and_infrastructure.investment_cost_usd.min.value'
    if col_inv in df.columns:
        df['cleaned_investment'] = df[col_inv].apply(parse_currency)
    else:
        print(f"Warning: {col_inv} not found.")
        df['cleaned_investment'] = 0 # Assume 0 if missing for now? No, safer to NaN.

    # 2. Clean Time to Revenue
    col_time_val = 'time_and_money_dynamics.time_to_first_revenue.value'
    col_time_unit = 'time_and_money_dynamics.time_to_first_revenue.unit'
    if col_time_val in df.columns:
        # Use apply with lambda to access both columns
        df['cleaned_months'] = df.apply(lambda x: parse_months(x[col_time_val], x.get(col_time_unit, 'months')), axis=1)
    
    # 3. Filter
    print(f"Filtering for Investment <= ${MAX_INVESTMENT} and Time <= {MAX_MONTHS_TO_REVENUE} months...")
    
    mask_invest = df['cleaned_investment'].fillna(0) <= MAX_INVESTMENT
    mask_time = df['cleaned_months'].fillna(MAX_MONTHS_TO_REVENUE) <= MAX_MONTHS_TO_REVENUE # If unknown treat as feasible? Or strict? Let's be lenient on NaN time if investment is confirmed low.
    
    # Category Filter
    col_cat = 'idea_classification.idea_category'
    if col_cat in df.columns:
        mask_cat = df[col_cat].astype(str).str.lower().apply(lambda x: any(c in x for c in PREFERRED_CATEGORIES))
    else:
        mask_cat = True
        
    filtered_df = df[mask_invest & mask_time & mask_cat].copy()
    
    # 4. Marketing/Skill check (heuristic)
    # Penalize "Network Effects" or "Sales" heavy items if possible, but for now just prioritize high Evidence Score
    col_evidence = 'reliability_and_hype_assessment.evidence_quality_score'
    if col_evidence in filtered_df.columns:
        filtered_df = filtered_df.sort_values(col_evidence, ascending=False)
        
    print(f"Found {len(filtered_df)} matches.")
    
    # 5. Generate Report
    with open(OUTPUT_REPORT, 'w', encoding='utf-8') as f:
        f.write("# Personalized Startup Idea Report\n\n")
        f.write(f"**Context**: Technical Founder, Investment < ${MAX_INVESTMENT}, Time < {MAX_MONTHS_TO_REVENUE} months.\n")
        f.write(f"**Found Matches**: {len(filtered_df)}\n\n")
        
        for _, row in filtered_df.iterrows():
            title = row.get('video_metadata.video_title', 'Untitled')
            url = row.get('video_metadata.video_url', '#')
            model = row.get('business_model_and_pricing.business_model_type', 'N/A')
            problem = row.get('idea_classification.problem_statement', 'N/A')
            inv = row.get('cleaned_investment', 'N/A')
            time = row.get('cleaned_months', 'N/A')
            
            f.write(f"## [{title}]({url})\n")
            f.write(f"- **The Idea**: {problem}\n")
            f.write(f"- **Why it fits**: Cost ~${inv:.0f}, Time ~{time:.1f} months.\n")
            f.write(f"- **Business Model**: {model}\n")
            
            # Insights
            insight = row.get('insight_synthesis.non_obvious_insights', '')
            if pd.notna(insight):
                f.write(f"- **Key Insight**: {insight}\n")
                
            f.write("\n---\n")

    print(f"Report generated at: {OUTPUT_REPORT}")

if __name__ == "__main__":
    main()
