import pandas as pd

def get_top_insights():
    df = pd.read_excel('data/final_analysis_master.xlsx')
    
    # Filter for high quality
    top_picks = df[
        (df['watch_recommendation'] == 'definitely') & 
        (df['pursue_percentage'] >= 80)
    ].sort_values(by='pursue_percentage', ascending=False)
    
    print(f"Found {len(top_picks)} top picks.")
    
    print("\n--- TOP 5 CASE STUDIES ---")
    for idx, row in top_picks.head(5).iterrows():
        title = row.get('Video Title') or row.get('video_title') or "Unknown Title"
        print(f"1. {title}")
        print(f"   - Revenue: {row['reported_revenue']}")
        print(f"   - Idea: {row['idea_category']} ({row['problem_type']})")
        print(f"   - Insight: {row['llm_insight_summary']}")
        print(f"   - Video ID: {row['video_id']}")
        print("-" * 40)

    print("\n--- STATS ---")
    print(f"Total Analyzed: {len(df)}")
    print("Idea Categories:")
    print(df['idea_category'].value_counts().head())
    print("\nPrimary Growth Channels:")
    print(df['primary_growth_channel'].value_counts().head())

if __name__ == "__main__":
    get_top_insights()
