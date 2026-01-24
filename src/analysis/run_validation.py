import pandas as pd
import json
import numpy as np

# Load Data
with open('data/analysis/analysis_results_corrected.json', 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

# Helper to flatten for easy analysis
def flatten_for_analysis(data):
    rows = []
    for item in data:
        analysis = item.get('analysis', {})
        vid_id = item.get('video_id')
        
        # Extract specific scores and fields needed for validation
        row = {
            'video_id': vid_id,
            'video_title': analysis.get('video_metadata', {}).get('video_title'),
            'pursue_percentage': analysis.get('high_level_verdict', {}).get('pursue_percentage'),
            'watch_recommendation': analysis.get('high_level_verdict', {}).get('watch_recommendation'),
            'confidence_trust_score': analysis.get('high_level_verdict', {}).get('confidence_trust_score'),
            'replicability_score_percent': analysis.get('replicability_analysis', {}).get('replicability_score_percent'),
            'replication_difficulty_score': analysis.get('replicability_analysis', {}).get('replication_difficulty_score'),
            'failure_risk_percent': analysis.get('risk_and_failure_analysis', {}).get('failure_risk_percent'),
            'data_completeness_score': analysis.get('data_completeness_score'),
            'entry_barrier_score': analysis.get('market_and_competition', {}).get('entry_barrier_score'),
            'competition_score': analysis.get('market_and_competition', {}).get('competition_score'),
            'idea_category': analysis.get('idea_classification', {}).get('idea_category'),
            'revenue_status': analysis.get('time_and_money_dynamics', {}).get('revenue_status'),
            'primary_growth_channel': analysis.get('execution_and_process', {}).get('primary_growth_channel'),
        }
        rows.append(row)
    return pd.DataFrame(rows)

df = flatten_for_analysis(raw_data)
print(f"Loaded {len(df)} records.\n")

print("--- 1. SCORE DISTRIBUTION ---")
metrics = ['pursue_percentage', 'replicability_score_percent', 'failure_risk_percent', 'confidence_trust_score', 'data_completeness_score']
for m in metrics:
    print(f"{m}: Mean={df[m].mean():.1f}, Min={df[m].min()}, Max={df[m].max()}")
    
print("\n--- 2. CATEGORICAL DOMINANCE ---")
cats = ['watch_recommendation', 'idea_category', 'revenue_status', 'primary_growth_channel']
for cat in cats:
    print(f"\n[{cat}]")
    print(df[cat].value_counts(normalize=True).head(3))

print("\n--- 3. INFERRED DATA ---")
print(f"Avg Data Completeness: {df['data_completeness_score'].mean():.1f}")
def count_inferred(obj):
    count = 0
    total = 0
    if isinstance(obj, dict):
        if 'source' in obj and obj['source'] == 'inferred':
            count += 1
            total += 1
        elif 'source' in obj and obj['source'] == 'explicit':
             total += 1
        for k, v in obj.items():
            c, t = count_inferred(v)
            count += c
            total += t
    elif isinstance(obj, list):
        for item in obj:
            c, t = count_inferred(item)
            count += c
            total += t
    return count, total
i_count, t_count = count_inferred(raw_data)
if t_count > 0:
    print(f"Inferred Fields: {i_count}/{t_count} ({i_count/t_count*100:.1f}%)")

print("\n--- 4. LOGICAL CONSISTENCY ---")
r1 = df[(df['replicability_score_percent'] > 80) & (df['entry_barrier_score'] > 8)]
print(f"Rule 1 (High Rep vs High Barrier): {len(r1)}")

r2 = df[(df['failure_risk_percent'] < 30) & (df['competition_score'] > 8)]
print(f"Rule 2 (Low Risk vs High Comp): {len(r2)}")

r3 = df[(df['pursue_percentage'] > 80) & (df['replication_difficulty_score'] > 8)]
print(f"Rule 3 (High Pursue vs Hard Rep): {len(r3)}")

r4 = df[(df['data_completeness_score'] < 50) & (df['confidence_trust_score'] > 8)]
print(f"Rule 4 (Low Data vs High Conf): {len(r4)}")

print("\n--- 6. OPTIMISM BIAS ---")
high_pursue = len(df[df['pursue_percentage'] > 70]) / len(df)
def_watch = len(df[df['watch_recommendation'] == 'definitely']) / len(df)
print(f"% Pursue > 70: {high_pursue*100:.1f}%")
print(f"% Definitely Watch: {def_watch*100:.1f}%")

print("\n--- 7. CORRELATIONS ---")
print("Replicability vs Failure Risk:", df['replicability_score_percent'].corr(df['failure_risk_percent']))
print("Competition vs Failure Risk:", df['competition_score'].corr(df['failure_risk_percent']))
print("Completeness vs Confidence:", df['data_completeness_score'].corr(df['confidence_trust_score']))
