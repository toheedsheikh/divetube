import json
import os

notebook_structure = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Deep Dive Visual Analysis: The State of SaaS 2026\n",
    "\n",
    "**Objective**: Uncover hidden patterns, correlation, and the \"Golden Path\" to success using the DiveTube dataset.\n",
    "\n",
    "## Dimensions of Analysis\n",
    "1. **Market Opportunity**: Finding Blue Oceans.\n",
    "2. **Builder's Equation**: Cost vs. Speed.\n",
    "3. **Tech & Skills**: Stacks and leverage.\n",
    "4. **Founder Profiles**: Experience vs. Execution.\n",
    "5. **Risk & Reality**: Hype detection.\n",
    "6. **Financials**: Revenue patterns.\n",
    "7. **The Golden Path**: Multivariate success predictors.\n",
    "8. **Text Forensics**: NLP on titles and problem statements.\n",
    "9. **Efficiency**: The \"Lazy Founder\" Index.\n",
    "10. **Outlier Anatomy**: Deconstructing Unicorns."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "import plotly.express as px\n",
    "import plotly.graph_objects as go\n",
    "from sklearn.decomposition import PCA\n",
    "from sklearn.preprocessing import StandardScaler, MultiLabelBinarizer\n",
    "from sklearn.feature_extraction.text import TfidfVectorizer\n",
    "from sklearn.manifold import TSNE\n",
    "from sklearn.tree import DecisionTreeClassifier, plot_tree\n",
    "from wordcloud import WordCloud\n",
    "import re\n",
    "\n",
    "# Settings\n",
    "sns.set_theme(style=\"whitegrid\", palette=\"turbo\")\n",
    "plt.rcParams['figure.figsize'] = (12, 8)\n",
    "pd.set_option('display.max_columns', None)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Data Loading & Preprocessing"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Load Data\n",
    "df = pd.read_excel('../../data/detailed_analysis_master.xlsx')\n",
    "print(f\"Loaded {df.shape[0]} records.\")\n",
    "\n",
    "# --- HELPER FUNCTIONS FOR CLEANING ---\n",
    "def parse_currency(val):\n",
    "    if pd.isna(val): return np.nan\n",
    "    val = str(val).lower().replace(',', '').replace('$', '').strip()\n",
    "    \n",
    "    # Extract number (digits and dots)\n",
    "    matches = re.findall(r\"[\\d\\.]+\", val)\n",
    "    if not matches: return np.nan\n",
    "    \n",
    "    num_str = matches[0]\n",
    "    # Edge case: if match is just '.' or empty\n",
    "    if num_str == '.' or not num_str: return np.nan\n",
    "\n",
    "    try:\n",
    "        num = float(num_str)\n",
    "    except ValueError:\n",
    "        return np.nan\n",
    "\n",
    "    if 'k' in val: return num * 1000\n",
    "    if 'm' in val: return num * 1000000\n",
    "    return num\n",
    "\n",
    "def clean_list_column(col_data):\n",
    "    # Handle columns that might need splitting by comma\n",
    "    return col_data.astype(str).str.split(',').explode().str.strip()\n",
    "\n",
    "# PREPROCESSING\n",
    "\n",
    "# 1. Clean Revenue\n",
    "if 'financial_quality.reported_revenue' in df.columns:\n",
    "    df['cleaned_revenue'] = df['financial_quality.reported_revenue'].apply(parse_currency)\n",
    "\n",
    "# 2. Clean Detailed Cost\n",
    "if 'cost_and_infrastructure.investment_cost_usd.min.value' in df.columns:\n",
    "    df['investment_min'] = df['cost_and_infrastructure.investment_cost_usd.min.value'].apply(parse_currency)\n",
    "    # Fallback to parsing if it's mixed\n",
    "    # Assumes numeric in Excel, but safety check\n",
    "\n",
    "# 3. Time to Build (Normalize to weeks)\n",
    "def parse_time(val, unit):\n",
    "    if pd.isna(val): return np.nan\n",
    "    try:\n",
    "        val = float(val)\n",
    "    except:\n",
    "        return np.nan\n",
    "    \n",
    "    unit = str(unit).lower()\n",
    "    if 'month' in unit: return val * 4.3\n",
    "    if 'year' in unit: return val * 52\n",
    "    if 'day' in unit: return val / 7\n",
    "    return val # assume weeks if unspecified or 'week'\n",
    "\n",
    "if 'execution_and_process.time_requirement_to_build.value' in df.columns:\n",
    "    df['build_weeks'] = df.apply(lambda x: parse_time(x['execution_and_process.time_requirement_to_build.value'], \n",
    "                                                      x.get('execution_and_process.time_requirement_to_build.unit', 'weeks')), axis=1)\n",
    "\n",
    "print(\"Preprocessing Complete.\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Market Opportunity: Blue Ocean Matrix\n",
    "Plotting Market Saturation vs Entry Barrier to find the 'Sweet Spot' (Low Saturation, Low/Mid Barrier)."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "col_sar = 'market_and_competition.market_saturation_score'\n",
    "col_barrier = 'market_and_competition.entry_barrier_score'\n",
    "col_idea = 'idea_classification.idea_category'\n",
    "\n",
    "if col_sar in df.columns and col_barrier in df.columns:\n",
    "    fig = px.scatter(df, x=col_sar, y=col_barrier, \n",
    "                     color=col_idea if col_idea in df.columns else None,\n",
    "                     hover_data=['video_metadata.video_title'] if 'video_metadata.video_title' in df.columns else None,\n",
    "                     size='analysis.data_completeness_score' if 'analysis.data_completeness_score' in df.columns else None,\n",
    "                     title='Blue Ocean Matrix: Saturation vs Barrier',\n",
    "                     labels={col_sar: 'Market Saturation (1-10)', col_barrier: 'Entry Barrier (1-10)'})\n",
    "    \n",
    "    # Add Quadrant annotations\n",
    "    fig.add_shape(type=\"rect\", x0=0, y0=0, x1=5, y1=5, fillcolor=\"green\", opacity=0.1, layer=\"below\", line_width=0)\n",
    "    fig.add_annotation(x=2.5, y=2.5, text=\"BLUE OCEAN\", showarrow=False, font=dict(color=\"green\", size=20))\n",
    "    \n",
    "    fig.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. The Builder's Equation\n",
    "Is spending more money correlated with higher revenue? (Log Scale)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "if 'cleaned_revenue' in df.columns and 'investment_min' in df.columns:\n",
    "    plt.figure(figsize=(10, 6))\n",
    "    sns.scatterplot(data=df, x='investment_min', y='cleaned_revenue', hue='idea_classification.idea_category', size='build_weeks', sizes=(20, 200))\n",
    "    plt.xscale('log')\n",
    "    plt.yscale('log')\n",
    "    plt.title('Investment vs Revenue (Log Scale)')\n",
    "    plt.xlabel('Investment Cost (USD)')\n",
    "    plt.ylabel('Reported Revenue (Annualized USD Estimate)')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Technology & Skills: The No-Code Ceiling\n",
    "Do 'No-Code' projects hit a revenue limit compared to Custom Code?"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "col_nocode = 'technology_and_tools.no_code_or_low_code_used'\n",
    "if col_nocode in df.columns and 'cleaned_revenue' in df.columns:\n",
    "    plt.figure(figsize=(8, 6))\n",
    "    sns.boxplot(x=col_nocode, y='cleaned_revenue', data=df)\n",
    "    plt.yscale('log')\n",
    "    plt.title('The No-Code Ceiling: Revenue Distribution')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Founder Profiles: Experience Leverage\n",
    "Does prior relevant experience lead to better execution scores?"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "col_exp = 'founder_details.prior_experience_relevant'\n",
    "col_exec = 'execution_and_process.execution_consistency_required_score'\n",
    "if col_exp in df.columns and col_exec in df.columns:\n",
    "    plt.figure(figsize=(10, 6))\n",
    "    sns.violinplot(x=col_exp, y=col_exec, data=df)\n",
    "    plt.title('Experience vs Execution Consistency')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. Risk, Hype & Reality: The BS Detector\n",
    "Scatter of Hype Percent vs Evidence Quality. Projects in the bottom-right (Low Hype, High Evidence) are 'Hidden Gems'."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "col_hype = 'reliability_and_hype_assessment.reality_vs_hype_breakdown.hype_percent'\n",
    "col_evidence = 'reliability_and_hype_assessment.evidence_quality_score'\n",
    "if col_hype in df.columns and col_evidence in df.columns:\n",
    "    fig = px.scatter(df, x=col_hype, y=col_evidence, \n",
    "                     hover_name='video_metadata.video_title',\n",
    "                     color='idea_classification.idea_category',\n",
    "                     title='BS Detector: Hype vs Evidence',\n",
    "                     labels={col_hype: 'Hype %', col_evidence: 'Evidence Quality (1-10)'})\n",
    "    \n",
    "    fig.add_shape(type=\"rect\", x0=0, y0=7, x1=30, y1=10, fillcolor=\"gold\", opacity=0.2, layer=\"below\", line_width=0)\n",
    "    fig.add_annotation(x=15, y=8.5, text=\"HIDDEN GEMS\", showarrow=False)\n",
    "    fig.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 6. Financial Reality: Revenue Tiers"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Sankey-like visualization using Parallel Categories\n",
    "cols = ['idea_classification.idea_category', 'business_model_and_pricing.business_model_type', 'time_and_money_dynamics.revenue_status']\n",
    "cols = [c for c in cols if c in df.columns]\n",
    "\n",
    "if len(cols) > 1:\n",
    "    fig = px.parallel_categories(df, dimensions=cols, title=\"Flow: Category -> Model -> Status\")\n",
    "    fig.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 7. The Golden Path (Multivariate Decision Tree)\n",
    "Using a Decision Tree to predict if a project gets a high 'Watch Recommendation' score based on input features."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "target_col = 'idea_classification.idea_category'\n",
    "feature_cols = [\n",
    "    'investment_min', \n",
    "    'build_weeks',\n",
    "    'cost_and_infrastructure.infra_complexity_score',\n",
    "    'skills_and_resources_required.team_size_required'\n",
    "]\n",
    "\n",
    "df_clean = df.dropna(subset=feature_cols + [target_col]).copy()\n",
    "\n",
    "    # Encode categorical variables (none in features now, but kept for safety)\n",
    "    categorical_cols = df_clean[feature_cols].select_dtypes(include=['object']).columns\n",
    "    if not categorical_cols.empty:\n",
    "        df_encoded = pd.get_dummies(df_clean[feature_cols], columns=categorical_cols, drop_first=True)\n",
    "    else:\n",
    "        df_encoded = df_clean[feature_cols]\n",
    "\n",
    "    if not df_clean.empty:\n",
    "        y = df_clean[target_col] # Multi-class target\n",
    "        X = df_encoded.fillna(0)\n",
    "        \n",
    "        # Train Tree\n",
    "        dt = DecisionTreeClassifier(max_depth=4, random_state=42, min_samples_leaf=5)\n",
    "        dt.fit(X, y)\n",
    "        \n",
    "        plt.figure(figsize=(25, 12))\n",
    "        plot_tree(dt, feature_names=X.columns, class_names=dt.classes_, filled=True, fontsize=10, impurity=False)\n",
    "        plt.title('The Golden Path: Which Startup Idea fits your Resources?')\n",
    "        plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 8. Text Forensics: Trigger Words\n",
    "Which words in titles correlate with high Hype scores?"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "if col_hype in df.columns and 'video_metadata.video_title' in df.columns:\n",
    "    # Create a small dataframe for text analysis\n",
    "    text_df = df[['video_metadata.video_title', col_hype]].dropna()\n",
    "    \n",
    "    # Vectorize\n",
    "    tfidf = TfidfVectorizer(stop_words='english', max_features=100)\n",
    "    X_text = tfidf.fit_transform(text_df['video_metadata.video_title'])\n",
    "    words = tfidf.get_feature_names_out()\n",
    "    \n",
    "    # Calculate correlation of each word with hype score\n",
    "    word_corrs = []\n",
    "    hype_scores = text_df[col_hype].values\n",
    "    \n",
    "    dense_X = X_text.todense()\n",
    "    for i, word in enumerate(words):\n",
    "        word_vec = np.array(dense_X[:, i]).flatten()\n",
    "        if np.std(word_vec) > 0: # Avoid constant words\n",
    "            corr = np.corrcoef(word_vec, hype_scores)[0, 1]\n",
    "            word_corrs.append({'word': word, 'corr': corr})\n",
    "            \n",
    "    df_corrs = pd.DataFrame(word_corrs).sort_values('corr', ascending=False)\n",
    "    \n",
    "    plt.figure(figsize=(12, 6))\n",
    "    sns.barplot(x='corr', y='word', data=df_corrs.head(15), palette='Reds_r')\n",
    "    plt.title('Trigger Words: Highest Correlation with Hype Score')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 9. Efficiency: Lazy Founder Index\n",
    "Revenue / Build Time. Who made the most money with the least time?"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "if 'cleaned_revenue' in df.columns and 'build_weeks' in df.columns:\n",
    "    df['lazy_index'] = df['cleaned_revenue'] / (df['build_weeks'].replace(0, 1))\n",
    "    \n",
    "    top_lazy = df.sort_values('lazy_index', ascending=False).head(10)\n",
    "    \n",
    "    plt.figure(figsize=(10, 6))\n",
    "    sns.barplot(x='lazy_index', y='video_metadata.video_title', data=top_lazy, palette='Greens_r')\n",
    "    plt.title('The Lazy Founder Index: Revenue per Week of Build')\n",
    "    plt.xlabel('Revenue ($) per Week Built')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 10. Outlier Anatomy: Converting Unicorns\n",
    "Comparing the top 5% revenue earners to average."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "cols_radar = [\n",
    "    'market_and_competition.market_saturation_score',\n",
    "    'market_and_competition.entry_barrier_score',\n",
    "    'execution_and_process.execution_consistency_required_score',\n",
    "    'reliability_and_hype_assessment.evidence_quality_score'\n",
    "]\n",
    "\n",
    "if 'cleaned_revenue' in df.columns and all(c in df.columns for c in cols_radar):\n",
    "    top_5_pct = df['cleaned_revenue'].quantile(0.95)\n",
    "    \n",
    "    df['is_unicorn'] = df['cleaned_revenue'] > top_5_pct\n",
    "    \n",
    "    radar_data = df.groupby('is_unicorn')[cols_radar].mean().reset_index()\n",
    "    \n",
    "    # Radar Chart\n",
    "    categories = cols_radar\n",
    "    \n",
    "    fig = go.Figure()\n",
    "    \n",
    "    for i, row in radar_data.iterrows():\n",
    "        name = \"Unicorns (Top 5%)\" if row['is_unicorn'] else \"Average Projects\"\n",
    "        fig.add_trace(go.Scatterpolar(\n",
    "              r=row[cols_radar].values,\n",
    "              theta=cols_radar,\n",
    "              fill='toself',\n",
    "              name=name\n",
    "        ))\n",
    "    \n",
    "    fig.update_layout(\n",
    "      polar=dict(\n",
    "        radialaxis=dict(\n",
    "          visible=True,\n",
    "          range=[0, 10]\n",
    "        )),\n",
    "      showlegend=True,\n",
    "      title=\"Unicorn DNA: What makes top earners different?\"\n",
    "    )\n",
    "    \n",
    "    fig.show()"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.8.5"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}

output_path = r'c:\Users\user\PROJECTS\DiveTube\src\analysis\deep_dive_analysis.ipynb'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(notebook_structure, f, indent=2)

print(f"Deep Dive Notebook created at: {output_path}")
