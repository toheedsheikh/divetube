import pandas as pd

excel_path = r'c:\Users\user\PROJECTS\DiveTube\data\detailed_analysis_master.xlsx'

try:
    df = pd.read_excel(excel_path)
    col = 'skills_and_resources_required.team_size_required'
    if col in df.columns:
        print(f"Unique values in {col}:")
        print(df[col].value_counts().head(10))
    else:
        print(f"{col} not found")
            
except Exception as e:
    print(f"Error: {e}")

