import nbformat as nbf
import os

# Define output path
notebook_path = r'c:\Users\user\PROJECTS\DiveTube\src\analysis\tech_stack_deep_dive.ipynb'

# Create a new notebook object
nb = nbf.v4.new_notebook()

# Define the cells
cells = [
    # 1. Imports & Setup
    nbf.v4.new_code_cell("""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import re
from collections import Counter

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

# Input file
INPUT_FILE = r'../../data/detailed_analysis_master.xlsx'
"""),

    # 2. Data Loading & Cleaning Function
    nbf.v4.new_code_cell("""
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
    return val

# Load Data
try:
    df = pd.read_excel(INPUT_FILE)
    print("Data loaded successfully.")
except Exception as e:
    print(f"Error loading data: {e}")
    # Stop execution if load fails
    raise
"""),

    # 3. Preprocessing Tech Columns
    nbf.v4.new_code_cell("""
# Clean and Extract Tech Stacks
def clean_tech_list(val):
    if pd.isna(val): return []
    # Replace newlines with commas, then split
    val = str(val).replace('\\n', ',')
    items = [x.strip() for x in val.split(',') if x.strip()]
    return items

# List of tech columns to aggregate
tech_cols = [
    'technology_and_tools.tech_stack.frontend',
    'technology_and_tools.tech_stack.backend',
    'technology_and_tools.tech_stack.database',
    'technology_and_tools.tech_stack.hosting_infra',
    'technology_and_tools.tech_stack.third_party_tools', # This seems to be the main one for 3rd party
    'technology_and_tools.third_party_tools' # Double check if this is duplicate or extra
]

# Create a combined 'all_tech' column
def combine_tech(row):
    combined = []
    for col in tech_cols:
        if col in row.index:
            combined.extend(clean_tech_list(row[col]))
    # Remove duplicates
    return list(set(combined))

df['all_tech'] = df.apply(combine_tech, axis=1)

# Clean Metrics
col_invest = 'cost_and_infrastructure.investment_cost_usd.min.value'
if col_invest in df.columns:
    df['investment_usd'] = df[col_invest].apply(parse_currency)
else:
    df['investment_usd'] = np.nan

col_monthly = 'cost_and_infrastructure.ongoing_monthly_cost_usd.value'
if col_monthly in df.columns:
    df['monthly_cost_usd'] = df[col_monthly].apply(parse_currency)
else:
    df['monthly_cost_usd'] = np.nan

col_rev = 'financial_quality.reported_revenue'
if col_rev in df.columns:
    df['revenue_usd'] = df[col_rev].apply(parse_currency)
else:
    df['revenue_usd'] = np.nan

# Time cleaning
time_val = 'time_and_money_dynamics.time_to_first_revenue.value'
time_unit = 'time_and_money_dynamics.time_to_first_revenue.unit'
if time_val in df.columns:
    df['months_to_revenue'] = df.apply(lambda x: parse_months(x[time_val], x.get(time_unit, 'months')), axis=1)

print("Data cleaning complete.")
"""),

    # 4. Analysis: Most Popular Technologies
    nbf.v4.new_code_cell("""
# Flatten all tech items
all_technologies = [tech for sublist in df['all_tech'] for tech in sublist]
tech_counts = Counter(all_technologies)
top_tech = tech_counts.most_common(20)

# Plot
tech_df = pd.DataFrame(top_tech, columns=['Technology', 'Count'])

fig = px.bar(tech_df, x='Count', y='Technology', orientation='h', 
             title='Top 20 Most Popular Technologies & Tools',
             text='Count', color='Count', color_continuous_scale='Viridis')
fig.update_layout(yaxis=dict(autorange="reversed"))
fig.show()
"""),

    # 5. Analysis: Tech vs Revenue (Do Python apps earn more?)
    nbf.v4.new_code_cell("""
# Filter for top technologies to avoid noise
top_tech_names = [x[0] for x in top_tech[:10]] # Top 10

tech_revenue_data = []

for tech in top_tech_names:
    # Find rows where this tech is present
    subset = df[df['all_tech'].apply(lambda x: tech in x)]
    if not subset.empty:
        # Get revenues (drop NaNs)
        revs = subset['revenue_usd'].dropna()
        for r in revs:
            tech_revenue_data.append({'Technology': tech, 'Revenue': r})

rev_df = pd.DataFrame(tech_revenue_data)

if not rev_df.empty:
    plt.figure(figsize=(14, 8))
    sns.boxplot(data=rev_df, x='Technology', y='Revenue', palette='Set2')
    plt.yscale('log')
    plt.title('Revenue Distribution by Top Technologies (Log Scale)')
    plt.ylabel('Monthly Revenue (USD)')
    plt.xticks(rotation=45)
    plt.show()
else:
    print("Not enough revenue data for comparison.")
"""),

    # 6. Analysis: Tech vs Speed (Which stack ships fastest?)
    nbf.v4.new_code_cell("""
tech_speed_data = []

for tech in top_tech_names:
    subset = df[df['all_tech'].apply(lambda x: tech in x)]
    if not subset.empty:
        times = subset['months_to_revenue'].dropna()
        for t in times:
            tech_speed_data.append({'Technology': tech, 'MonthsToRevenue': t})

speed_df = pd.DataFrame(tech_speed_data)

if not speed_df.empty:
    plt.figure(figsize=(14, 8))
    sns.violinplot(data=speed_df, x='Technology', y='MonthsToRevenue', palette='coolwarm')
    plt.title('Time to First Revenue by Technology')
    plt.ylabel('Months')
    plt.xticks(rotation=45)
    plt.ylim(0, 12) # Focus on first year
    plt.show()
"""),

    # 7. Analysis: No-Code vs Code (Cost & Speed)
    nbf.v4.new_code_cell("""
col_nocode = 'technology_and_tools.tech_stack.no_code_or_low_code_used'
if col_nocode in df.columns:
    df['is_nocode'] = df[col_nocode].fillna(0).astype(bool)
    
    # Fill NaNs in investment for size mapping (Plotly size cannot be NaN)
    # Using a minimum size of 10 for visibility if 0, or just 0
    df_plot = df.copy()
    df_plot['investment_usd'] = df_plot['investment_usd'].fillna(0)
    
    fig = px.scatter(df_plot, x='months_to_revenue', y='revenue_usd', color='is_nocode',
                     size='investment_usd', hover_data=['all_tech'],
                     log_y=True, title='No-Code vs Code: Speed vs Revenue',
                     labels={'is_nocode': 'No-Code/Low-Code used', 'months_to_revenue': 'Months to Revenue'})
    fig.show()
"""),

    # 8. Analysis: Tech x Idea Category Heatmap
    nbf.v4.new_code_cell("""
# Create a matrix of Tech (Rows) x Category (Cols)
cat_col = 'idea_classification.idea_category'
if cat_col in df.columns:
    # Get top 5 categories
    top_cats = df[cat_col].value_counts().head(5).index.tolist()
    
    matrix_data = []
    for tech in top_tech_names:
        row = []
        for cat in top_cats:
            count = len(df[ (df['all_tech'].apply(lambda x: tech in x)) & (df[cat_col] == cat) ])
            row.append(count)
        matrix_data.append(row)
        
    heatmap_df = pd.DataFrame(matrix_data, index=top_tech_names, columns=top_cats)
    
    plt.figure(figsize=(12, 8))
    sns.heatmap(heatmap_df, annot=True, cmap='Blues', fmt='d')
    plt.title('Technology Usage by Idea Category')
    plt.show()
"""),
    
    # 9. Conclusion
    nbf.v4.new_markdown_cell("""
## Key Takeaways
- **Popularity**: Lists the most widely used tools (often proxies for "standard" stacks like React/Next.js or AI tools like OpenAI).
- **Revenue**: Does using "enterprisey" tech correlate with higher revenue, or do simple stacks win?
- **Speed**: Shows if No-Code actually delivers faster time-to-revenue.
""")
]

nb.cells = cells

# Save the notebook
with open(notebook_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print(f"Deep Dive Tech Notebook created at: {notebook_path}")
