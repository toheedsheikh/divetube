import os
import time
import logging
import google.generativeai as genai
from typing import Dict, Optional, List
from dotenv import load_dotenv

# Setup logging
logger = logging.getLogger(__name__)

class GeminiAnalyzer:
    """
    Client for interacting with Google Gemini API to analyze transcripts.
    """
    
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        load_dotenv()
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.error("GEMINI_API_KEY not found in environment variables")
            raise ValueError("GEMINI_API_KEY is required")
            
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model_name)
        logger.info(f"GeminiAnalyzer initialized with model: {model_name}")

    def analyze_transcript(self, transcript_text: str, prompt_template: str) -> Optional[str]:
        """
        Analyze a single transcript using the provided prompt.
        
        Args:
            transcript_text (str): The video transcript content
            prompt_template (str): The prompt instructions for the LLM
            
        Returns:
            Optional[str]: The LLM's response text, or None if failed
        """
        if not transcript_text:
            logger.warning("Empty transcript provided for analysis")
            return None

        try:
            # Construct the final prompt
            full_prompt = f"{prompt_template}\n\nTRANSCRIPT:\n{transcript_text}"
            
            # Rate limit handling (simple sleep for now)
            # Gemini free tier has limits, putting a small pause might help stability
            time.sleep(2) 
            
            logger.info("Sending request to Gemini...")
            response = self.model.generate_content(full_prompt)
            
            if response.text:
                return response.text
            else:
                logger.warning("Gemini returned empty response")
                return None
                
        except Exception as e:
            logger.error(f"Error analyzing transcript with Gemini: {e}")
            return None

    def analyze_batch(self, transcripts: List[Dict], prompt_template: str) -> List[Dict]:
        """
        Process a batch of transcripts and add analysis results.
        
        Args:
            transcripts (List[Dict]): List of transcript records
            prompt_template (str): Analysis prompt
            
        Returns:
            List[Dict]: The transcripts enriched with analysis results
        """
        logger.info(f"Starting batch analysis for {len(transcripts)} transcripts")
        
        results = []
        for i, record in enumerate(transcripts, 1):
            text = record.get('Transcript', '')
            vid_id = record.get('Video ID', 'Unknown')
            
            logger.info(f"[{i}/{len(transcripts)}] Analyzing {vid_id}...")
            
            analysis = self.analyze_transcript(text, prompt_template)
            
            # Clone record to avoid mutating original if needed
            new_record = record.copy()
            new_record['Analysis'] = analysis if analysis else "Analysis Failed"
            results.append(new_record)
            
        return results
