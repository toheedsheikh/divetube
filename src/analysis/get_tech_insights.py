import pandas as pd
import numpy as np
import re
from collections import Counter

INPUT_FILE = r'c:\Users\user\PROJECTS\DiveTube\data\detailed_analysis_master.xlsx'

def parse_currency(val):
    if pd.isna(val): return np.nan
    val = str(val).lower().replace(',', '').replace('$', '').strip()
    matches = re.findall(r"[\d\.]+", val)
    if not matches: return np.nan
    try:
        num = float(matches[0])
        if 'k' in val: return num * 1000
        if 'm' in val: return num * 1000000
        return num
    except: return np.nan

def clean_tech_list(val):
    if pd.isna(val): return []
    val = str(val).replace('\\n', ',')
    return [x.strip() for x in val.split(',') if x.strip()]

def main():
    try:
        df = pd.read_excel(INPUT_FILE)
    except Exception as e:
        print(e)
        return

    # Aggregate Tech
    tech_cols = [
        'technology_and_tools.tech_stack.frontend',
        'technology_and_tools.tech_stack.backend',
        'technology_and_tools.tech_stack.database',
        'technology_and_tools.tech_stack.hosting_infra',
        'technology_and_tools.tech_stack.third_party_tools',
        'technology_and_tools.third_party_tools'
    ]
    
    def combine_tech(row):
        combined = []
        for col in tech_cols:
            if col in row.index:
                combined.extend(clean_tech_list(row[col]))
        return list(set(combined))

    df['all_tech'] = df.apply(combine_tech, axis=1)
    
    # Revenue
    col_rev = 'financial_quality.reported_revenue'
    if col_rev in df.columns:
        df['revenue'] = df[col_rev].apply(parse_currency)
    else:
        df['revenue'] = np.nan

    # 1. Popularity
    all_technologies = [t for sub in df['all_tech'] for t in sub]
    counts = Counter(all_technologies).most_common(15)
    print("--- TOP 15 TECH ---")
    for t, c in counts:
        print(f"{t}: {c}")
        
    # 2. Tech vs Revenue
    print("\n--- AVG REVENUE BY TECH (Top 10) ---")
    for t, _ in counts[:10]:
        subset = df[df['all_tech'].apply(lambda x: t in x)]
        avg_rev = subset['revenue'].mean()
        high_rev = subset['revenue'].max()
        print(f"{t}: Avg=${avg_rev:,.0f} | Max=${high_rev:,.0f} (n={len(subset)})")

    # 3. No-Code Analysis
    col_nocode = 'technology_and_tools.tech_stack.no_code_or_low_code_used'
    if col_nocode in df.columns:
        df['is_nocode'] = df[col_nocode].fillna(0).astype(bool)
        print("\n--- CODE vs NO-CODE REVENUE ---")
        print(df.groupby('is_nocode')['revenue'].describe()[['count', 'mean', 'max']])

if __name__ == "__main__":
    main()
