
import json
import re
import os

INPUT_FILE = r'c:\Users\user\PROJECTS\DiveTube\data\transcripts\merged_data.json'
OUTPUT_FILE = r'c:\Users\user\PROJECTS\DiveTube\data\analysis\transcript_gold_nuggets.md'

KEYWORDS = {
    "Growth & Marketing": ["marketing", "reddit", "seo", "tiktok", "launch", "traffic", "users", "growth", "ads", "advertising", "viral", "distribution"],
    "Tech Stack": ["stack", "built with", "next.js", "supabase", "firebase", "python", "cursor", "v0", "bolt", "react", "flutter", "database", "hosting"],
    "Money & Metrics": ["revenue", "mrr", "cost", "profit", "spent", "paid", "$"],
    "Steps & Advice": ["step 1", "step 2", "first thing", "advice", "mistake", "lesson", "playbook", "strategy", "if i started over"]
}

def extract_sentences_with_context(text, keywords, window=1):
    sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', text)
    hits = []
    
    for i, sentence in enumerate(sentences):
        lower_sent = sentence.lower()
        if any(k in lower_sent for k in keywords):
            # Grab context
            start = max(0, i - window)
            end = min(len(sentences), i + window + 1)
            chunk = " ".join(sentences[start:end])
            hits.append(chunk)
            
    return list(set(hits)) # Dedupe

def main():
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"Loaded {len(data)} videos.")
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as out:
        out.write("# Transcript Gold Nuggets\n\n")
        
        for video in data:
            title = video.get('Video Title', 'Unknown')
            vid_id = video.get('Video ID', '')
            url = video.get('video_url', '')
            transcript = video.get('Transcript', '')
            
            if not transcript:
                continue
                
            out.write(f"## [{title}]({url})\n\n")
            
            for category, keys in KEYWORDS.items():
                hits = extract_sentences_with_context(transcript, keys)
                if hits:
                    out.write(f"### {category}\n")
                    # Limit to top 5 most relevant or just list them? 
                    # Let's list unique ones but keep it somewhat concise.
                    # Actually, for "goldmine", we want detail.
                    for hit in hits[:10]: # Cap at 10 to avoid wall of text
                        cleaned = hit.replace('\n', ' ').strip()
                        out.write(f"- \"{cleaned}\"\n")
                    out.write("\n")
            
            out.write("---\n\n")

    print(f"Extraction complete. Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
