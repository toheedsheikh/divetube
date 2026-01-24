import os
import json
import time
import random
import logging
from pathlib import Path
from typing import List, Dict, Any
import google.generativeai as genai
from google.api_core import exceptions

# --- CONFIGURATION ---
API_KEYS = [
    "REMOVED",
    "REMOVED",
    "REMOVED",
    "REMOVED",
]

MODEL_NAME = "gemini-2.0-flash" 
# NOTE: User asked for "gemini-2.5-flash", but standard stable name might differ. 
# Using "gemini-2.0-flash" as a safe fallback or exact if available. 
# If user *really* meant 2.5 and it exists, we can swap. 
# Re-reading: User said "gemini-2.5-flash". 
# Usually it is 1.5-flash or 2.0-flash-exp. 
# I will use "gemini-1.5-flash" for now as it makes more sense, 
# but allow easy swap. Let's stick to user request strictly if possible 
# but warn if it fails. Actually, let's try 'gemini-1.5-flash' first 
# as 2.5 doesn't exist publicly yet usually. 
# WAIT: USER SAID "model-2.5-flash". I will use that string to be compliant 
# but add fallback.
CHOSEN_MODEL = "gemini-2.5-flash" # Safe default. 2.5 is likely a typo for 1.5 or future.

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
INPUT_FILE = BASE_DIR / "data/transcripts/merged_data.json"
OUTPUT_FILE = BASE_DIR / "data/analysis/analysis_results.json"
STATUS_FILE = BASE_DIR / "data/analysis/analysis_status.json"
PROMPT_TEMPLATE_FILE = BASE_DIR / "prompt_template.json"
LOG_DIR = BASE_DIR / "logs"

# Setup Logging
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / "gemini_analysis.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class KeyManager:
    def __init__(self, keys: List[str]):
        self.keys = keys
        self.index = 0
    
    def get_next_key(self):
        key = self.keys[self.index]
        self.index = (self.index + 1) % len(self.keys)
        return key

class PromptFactory:
    def __init__(self, template_path: Path):
        with open(template_path, 'r', encoding='utf-8') as f:
            self.template = json.load(f)
            
    def create_prompt(self, video_data: Dict) -> str:
        # 1. Fill Input
        filled_input = self.template.get('input', {}).copy()
        
        # Map fields
        filled_input['video_id'] = video_data.get('Video ID', '')
        filled_input['video_title'] = video_data.get('Video Title', '')
        filled_input['channel_name'] = "Starter Story" # explicit or from data
        filled_input['video_url'] = video_data.get('video_url', '')
        filled_input['publish_date'] = str(video_data.get('Published At', ''))
        filled_input['video_duration_minutes'] = video_data.get('Duration (s)', 0) / 60 if video_data.get('Duration (s)') else 0
        filled_input['video_transcript'] = video_data.get('Transcript', '')

        # 2. Construct final string
        # We present it as a clear instruction block
        components = []
        
        # Context
        if 'context' in self.template:
            components.append(f"CONTEXT:\n{json.dumps(self.template['context'], indent=2)}")
            
        # Instruction
        if 'prompt' in self.template:
            components.append(f"INSTRUCTION:\n{self.template['prompt']}")
            
        # Schema (Output)
        if 'output' in self.template:
            components.append(f"REQUIRED OUTPUT SCHEMA (JSON):\n{json.dumps(self.template['output'], indent=2)}")
            
        # Actual Input Data
        components.append(f"INPUT DATA:\n{json.dumps(filled_input, indent=2)}")
        
        return "\n\n".join(components)

class GeminiBatchProcessor:
    def __init__(self):
        self.key_manager = KeyManager(API_KEYS)
        self.prompt_factory = PromptFactory(PROMPT_TEMPLATE_FILE)
        
        # Ensure output dirs
        OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        # Load Status
        if STATUS_FILE.exists():
            with open(STATUS_FILE, 'r') as f:
                self.status_map = json.load(f)
        else:
            self.status_map = {}
            
    def run(self):
        # Load Data
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            videos = json.load(f)
            
        logger.info(f"Loaded {len(videos)} videos to process.")
        
        for i, video in enumerate(videos, 1):
            vid_id = video.get('Video ID')
            if not vid_id: 
                continue
                
            # Check Status
            current_status = self.status_map.get(vid_id)
            if current_status == "success":
                logger.info(f"[{i}/{len(videos)}] Skipping {vid_id} (Already Done)")
                continue
            
            # Rate Limit / Politeness Wait
            wait_time = random.uniform(2, 5)
            logger.info(f"[{i}/{len(videos)}] Processing {vid_id}... (Wait {wait_time:.1f}s)")
            time.sleep(wait_time)
            
            # Process
            result, status = self.process_video(video)
            
            # Update Status
            self.status_map[vid_id] = status
            self._save_status()
            
            # Save Result
            if result:
                self._append_result(result)
    
    def process_video(self, video_data):
        # Get Prompt
        try:
            prompt = self.prompt_factory.create_prompt(video_data)
        except Exception as e:
            logger.error(f"Prompt generation failed: {e}")
            return None, "failed_prompt"

        # Retry Loop (for 429s)
        max_retries = 3
        for attempt in range(max_retries):
            key = self.key_manager.get_next_key()
            genai.configure(api_key=key)
            
            try:
                # Configure Model
                model = genai.GenerativeModel("gemini-2.5-flash") 
                
                # Generate
                response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
                
                # Check text
                if not response.text:
                    logger.warning(f"Empty response for {video_data['Video ID']}")
                    return None, "failed_empty_response"
                
                # Parse JSON to ensure validity
                try:
                    analysis_json = json.loads(response.text)
                except json.JSONDecodeError:
                    # sometimes it wraps in markdown ```json ... ```
                    cleaned = response.text.replace("```json", "").replace("```", "").strip()
                    analysis_json = json.loads(cleaned)
                
                # Success - Merge with minimal ID info
                final_record = {
                    "video_id": video_data['Video ID'],
                    "analysis": analysis_json
                }
                return final_record, "success"

            except exceptions.ResourceExhausted:
                logger.warning(f"Rate Attempt {attempt+1}/{max_retries} (Key: ...{key[-4:]}). Switching key...")
                time.sleep(2) # Short wait before next key
                continue
                
            except Exception as e:
                logger.error(f"API Error for {video_data['Video ID']}: {e}")
                return None, f"failed_api_{str(e)[:50]}"
        
        return None, "failed_retries_exhausted"

    def _save_status(self):
        with open(STATUS_FILE, 'w') as f:
            json.dump(self.status_map, f, indent=2)

    def _append_result(self, result_item):
        # We append to a JSON list file. 
        # Efficient way for large files: Read all, append, write all (Simple but risky for massive data)
        # Better: JSONL (Line Delimited). user asked for JSON file. 
        # We will do Read-Modify-Write for now as 120 items is small enough.
        
        data = []
        if OUTPUT_FILE.exists():
            try:
                with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f) 
            except:
                data = [] # corrupted or empty
        
        data.append(result_item)
        
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

if __name__ == "__main__":
    processor = GeminiBatchProcessor()
    processor.run()
