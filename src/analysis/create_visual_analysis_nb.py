import json
import os

notebook_structure = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Comprehensive Visual Analysis\n",
    "\n",
    "This notebook provides a detailed visual analysis of the YouTube SaaS data, utilizing both the detailed spreadsheet and the raw JSON analysis results.\n",
    "\n",
    "**Objective**: Extract insights on founder backgrounds, business models, technologies, and content strategies using visualizations."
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
    "import json\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "from wordcloud import WordCloud\n",
    "from collections import Counter\n",
    "import ast\n",
    "\n",
    "# Visualization Settings\n",
    "sns.set_theme(style=\"whitegrid\", palette=\"viridis\")\n",
    "plt.rcParams['figure.figsize'] = (14, 7)\n",
    "plt.rcParams['font.size'] = 12"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Data Loading and Preparation"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Load Datasets\n",
    "excel_path = '../../data/detailed_analysis_master.xlsx'\n",
    "json_path = '../../data/analysis/analysis_results_corrected.json'\n",
    "\n",
    "try:\n",
    "    df = pd.read_excel(excel_path)\n",
    "    print(f\"Loaded Excel Data: {df.shape}\")\n",
    "    \n",
    "    with open(json_path, 'r', encoding='utf-8') as f:\n",
    "        raw_json = json.load(f)\n",
    "    print(f\"Loaded JSON Records: {len(raw_json)}\")\n",
    "except Exception as e:\n",
    "    print(f\"Error loading data: {e}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Dataset Overview\n",
    "Analyzing the completeness and basic properties of the analyzed videos."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Data Completeness Distribution\n",
    "if 'data_completeness_score' in df.columns:\n",
    "    plt.figure(figsize=(10, 5))\n",
    "    sns.histplot(df['data_completeness_score'], bins=20, kde=True, color='teal')\n",
    "    plt.title('Distribution of Data Completeness Scores')\n",
    "    plt.xlabel('Score')\n",
    "    plt.ylabel('Count')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Video Duration Distribution\n",
    "cols_to_check = ['video_metadata.video_duration_minutes', 'analysis.video_metadata.video_duration_minutes']\n",
    "duration_col = next((c for c in cols_to_check if c in df.columns), None)\n",
    "\n",
    "if duration_col:\n",
    "    plt.figure(figsize=(10, 5))\n",
    "    sns.kdeplot(df[duration_col], fill=True, color='purple')\n",
    "    plt.title('Video Duration Distribution')\n",
    "    plt.xlabel('Minutes')\n",
    "    plt.xlim(0, df[duration_col].max())\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Founder Insights\n",
    "Exploring the backgrounds and experience levels of the founders featured in the videos."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Founder Background Word Cloud\n",
    "background_col = 'founder_details.founder_background'\n",
    "if background_col in df.columns:\n",
    "    text = ' '.join(df[background_col].dropna().astype(str))\n",
    "    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)\n",
    "    \n",
    "    plt.figure(figsize=(12, 6))\n",
    "    plt.imshow(wordcloud, interpolation='bilinear')\n",
    "    plt.axis('off')\n",
    "    plt.title('Common Terms in Founder Backgrounds')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Business Models & Strategy\n",
    "What kind of business models are prevalent?"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Business Model visualization\n",
    "model_col = 'idea_classification.idea_category'\n",
    "if model_col in df.columns:\n",
    "    plt.figure(figsize=(10, 6))\n",
    "    # Split if there are multiple models per entry separated by comma\n",
    "    models = df[model_col].dropna().astype(str).str.split(',').explode().str.strip()\n",
    "    sns.countplot(y=models, order=models.value_counts().index[:10], palette='magma')\n",
    "    plt.title('Top 10 Business Models / Idea Categories')\n",
    "    plt.xlabel('Count')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. Technology & Tools\n",
    "Analyzing the tech stacks and tools used by founders."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Code vs No-Code\n",
    "tech_col = 'technology_and_tools.no_code_or_low_code_used'\n",
    "if tech_col in df.columns:\n",
    "    # Standardize values (handling different representations of True/False/Yes/No if needed)\n",
    "    # Assuming it might be boolean or strings\n",
    "    val_counts = df[tech_col].value_counts()\n",
    "    \n",
    "    plt.figure(figsize=(7, 7))\n",
    "    plt.pie(val_counts, labels=val_counts.index, autopct='%1.1f%%', colors=sns.color_palette('pastel'))\n",
    "    plt.title('Usage of No-Code / Low-Code Tools')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Most Popular Tools\n",
    "tools_col = 'technology_and_tools.data_tech_stack_category'\n",
    "# Or we can check raw JSON for specific tools if the column is messy\n",
    "all_tools = []\n",
    "\n",
    "# Try extracting from JSON for better granularity if possible, or fallback to DataFrame column\n",
    "for entry in raw_json:\n",
    "    try:\n",
    "        tech = entry.get('analysis', {}).get('technology_and_tools', {})\n",
    "        # Extract specific tools if listed in 'third_party_tools' or 'tech_stack'\n",
    "        # This depends on JSON structure, let's look at the DataFrame column 'technology_and_tools.third_party_tools'\n",
    "        pass\n",
    "    except:\n",
    "        pass\n",
    "\n",
    "if 'technology_and_tools.third_party_tools' in df.columns:\n",
    "    tools_series = df['technology_and_tools.third_party_tools'].dropna().astype(str)\n",
    "    # Split by comma or known delimiters\n",
    "    batch_tools = tools_series.str.split(',').explode().str.strip()\n",
    "    # Filter out empty strings or 'None'\n",
    "    batch_tools = batch_tools[~batch_tools.isin(['nan', 'None', '', '[]'])]\n",
    "    \n",
    "    plt.figure(figsize=(12, 8))\n",
    "    sns.countplot(y=batch_tools, order=batch_tools.value_counts().index[:20], palette='rocket')\n",
    "    plt.title('Top 20 Most Commonly Mentioned Tools')\n",
    "    plt.xlabel('Count')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 6. Content & Analysis\n",
    "Analysis of titles and hype assessment."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Titles Word Cloud\n",
    "title_col = 'video_metadata.video_title'\n",
    "if title_col in df.columns:\n",
    "    text = ' '.join(df[title_col].dropna().astype(str))\n",
    "    wordcloud = WordCloud(width=800, height=400, background_color='black', colormap='Wistia').generate(text)\n",
    "    \n",
    "    plt.figure(figsize=(12, 6))\n",
    "    plt.imshow(wordcloud, interpolation='bilinear')\n",
    "    plt.axis('off')\n",
    "    plt.title('Common Words in Video Titles')\n",
    "    plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Hype vs Reliability\n",
    "# Check for existence of reliability score\n",
    "hype_col = 'reliability_and_hype_assessment.reality_vs_hype_breakdown.hype_percent'\n",
    "if hype_col in df.columns:\n",
    "    plt.figure(figsize=(10, 5))\n",
    "    sns.histplot(df[hype_col], bins=10, kde=False, color='orange')\n",
    "    plt.title('Distribution of Hype Percent')\n",
    "    plt.xlabel('Hype Percent')\n",
    "    plt.ylabel('Count')\n",
    "    plt.show()"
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

output_path = r'c:\Users\user\PROJECTS\DiveTube\src\analysis\comprehensive_visual_analysis.ipynb'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(notebook_structure, f, indent=2)

print(f"Notebook created at: {output_path}")
