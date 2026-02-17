import pandas as pd

excel_path = r'c:\Users\user\PROJECTS\DiveTube\data\detailed_analysis_master.xlsx'

try:
    df = pd.read_excel(excel_path)
    print("Cost/Revenue Columns:")
    for c in df.columns:
        if 'cost' in c.lower() or 'revenue' in c.lower() or 'infra' in c.lower():
            print(f"'{c}'")
except Exception as e:
    print(f"Error: {e}")

