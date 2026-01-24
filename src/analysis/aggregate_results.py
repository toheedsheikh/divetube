import pandas as pd
import json
import os

# Paths
TRANSCRIPT_FILE = 'data/transcripts/merged_data.xlsx'
ANALYSIS_FILE = 'data/analysis/analysis_results_corrected.json'
OUTPUT_FILE = 'data/final_analysis_master.xlsx'

def load_data():
    # Load transcripts/metadata
    print(f"Loading metadata/transcripts from {TRANSCRIPT_FILE}...")
    df_meta = pd.read_excel(TRANSCRIPT_FILE)
    
    # Load analysis results
    print(f"Loading analysis results from {ANALYSIS_FILE}...")
    with open(ANALYSIS_FILE, 'r', encoding='utf-8') as f:
        analysis_data = json.load(f)
        
    # Flatten analysis data
    print("Flattening JSON data...")
    flattened_data = []
    
    for item in analysis_data:
        vid_id = item.get('video_id')
        analysis = item.get('analysis', {})
        
        # Extract fields safely
        flat_item = {
            'video_id': vid_id,
            'data_completeness': analysis.get('data_completeness_score'),
            
            # Founder
            'founder_name': analysis.get('founder_details', {}).get('founder_name'),
            'prior_experience_relevant': analysis.get('founder_details', {}).get('prior_experience_relevant'),
            
            # Verdict
            'watch_recommendation': analysis.get('high_level_verdict', {}).get('watch_recommendation'),
            'pursue_percentage': analysis.get('high_level_verdict', {}).get('pursue_percentage'),
            'confidence_score': analysis.get('high_level_verdict', {}).get('confidence_trust_score'),
            
            # Idea
            'idea_category': analysis.get('idea_classification', {}).get('idea_category'),
            'target_market': analysis.get('idea_classification', {}).get('target_market'),
            'problem_type': analysis.get('idea_classification', {}).get('problem_type'),
            'idea_originality': analysis.get('idea_classification', {}).get('idea_originality'),
            'solution_summary': analysis.get('idea_classification', {}).get('solution_summary'),
            
            # Build
            'time_to_build_value': analysis.get('execution_and_process', {}).get('time_requirement_to_build', {}).get('value'),
            'time_to_build_unit': analysis.get('execution_and_process', {}).get('time_requirement_to_build', {}).get('unit'),
            'tech_stack_frontend': ", ".join(analysis.get('technology_and_tools', {}).get('tech_stack', {}).get('frontend', [])),
            'tech_stack_backend': ", ".join(analysis.get('technology_and_tools', {}).get('tech_stack', {}).get('backend', [])),
            'no_code_used': analysis.get('technology_and_tools', {}).get('tech_stack', {}).get('no_code_or_low_code_used'),
            
            # Growth
            'primary_growth_channel': analysis.get('execution_and_process', {}).get('primary_growth_channel'),
            
            # Financials
            'revenue_status': analysis.get('time_and_money_dynamics', {}).get('revenue_status'),
            'reported_revenue': analysis.get('financial_quality', {}).get('reported_revenue'),
            'time_to_first_revenue': f"{analysis.get('time_and_money_dynamics', {}).get('time_to_first_revenue', {}).get('value')} {analysis.get('time_and_money_dynamics', {}).get('time_to_first_revenue', {}).get('unit')}",
            
            # Insights
            'llm_insight_summary': analysis.get('insight_synthesis', {}).get('llm_insight_summary')
        }
        flattened_data.append(flat_item)
        
    df_analysis = pd.DataFrame(flattened_data)
    print(f"Processed {len(df_analysis)} analysis records.")
    
    return df_meta, df_analysis

def merge_and_save(df_meta, df_analysis):
    print("Merging datasets...")
    # Normalize ID column in metadata to match analysis
    if 'Video ID' in df_meta.columns:
        df_meta = df_meta.rename(columns={'Video ID': 'video_id'})
        
    # Merge
    # We want to keep all analysis results, and attach metadata where possible.
    # OR we want to keep all videos and attach analysis?
    # Let's keep all Analysis results as the primary driver, since that's what we care about reporting on.
    df_final = pd.merge(df_analysis, df_meta, on='video_id', how='left')
    
    # Save
    print(f"Saving merged data (Shape: {df_final.shape}) to {OUTPUT_FILE}...")
    df_final.to_excel(OUTPUT_FILE, index=False)
    print("Done!")

if __name__ == "__main__":
    df_meta, df_analysis = load_data()
    merge_and_save(df_meta, df_analysis)
