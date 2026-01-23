"""
TranscriptAPI.com Client Module
Handles fetching transcripts via the REST API.
"""

import requests
import os
import time
from typing import Dict, Optional
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class TranscriptApiClient:
    """
    Client for TranscriptAPI.com
    Fetches transcripts for YouTube videos using the V2 API.
    """
    
    BASE_URL = "https://transcriptapi.com/api/v2/youtube/transcript"
    
    def __init__(self, api_key: str = None):
        """
        Initialize the client.
        
        Args:
            api_key (str): API key for TranscriptAPI.com. 
                          If None, tries to load from TRANSCRIPT_API_KEY env var.
        """
        self.api_key = api_key or os.getenv('TRANSCRIPT_API_KEY')
        
        if not self.api_key:
            logger.warning("TRANSCRIPT_API_KEY is not set. API calls will fail.")
            
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def get_transcript(self, video_id: str) -> Optional[Dict]:
        """
        Fetch transcript for a single video.
        
        Args:
            video_id (str): YouTube video ID
            
        Returns:
            Optional[Dict]: Transcript data in standardized format, or None if failed.
        """
        if not self.api_key:
            logger.error("Missing API Key")
            return None
            
        try:
            # Prepare parameters as per docs: GET request with video_url
            params = {
                "video_url": video_id,  # Docs say we can pass ID here
                "format": "json"        # Get JSON to extract metadata like language
            }
            
            logger.info(f"Fetching transcript for {video_id} from API...")
            
            response = requests.get(
                self.BASE_URL,
                headers=self.headers,
                params=params,
                timeout=30
            )
            
            # Handle response
            if response.status_code == 200:
                data = response.json()
                
                # Extract text from the segment list
                # Response format: { "transcript": [ {"text": "...", ...} ], "language": "en", ... }
                
                transcript_segments = data.get('transcript', [])
                full_text = ""
                
                if isinstance(transcript_segments, list):
                    full_text = " ".join([seg.get('text', '') for seg in transcript_segments])
                elif isinstance(transcript_segments, str):
                    full_text = transcript_segments
                
                if not full_text:
                    logger.warning(f"API returned 200 but no transcript text found for {video_id}")
                    return None
                    
                # Success! Return standardized format
                return {
                    'Video ID': video_id,
                    'Transcript': full_text,
                    'Transcript Language': data.get('language', 'en'),
                    'Transcript Length': len(full_text),
                    'Transcript Word Count': len(full_text.split()),
                    'Scraped Date': time.strftime("%Y-%m-%d"),
                    'Scraped Time': time.strftime("%H:%M:%S"),
                }
                
            elif response.status_code == 401:
                logger.error("API Key Invalid or Unauthorized")
                return None
            elif response.status_code == 402:
                logger.error("Payment Required / Credits Exhausted")
                return None
            elif response.status_code == 429:
                logger.error("Rate Limit Exceeded")
                return None
            elif response.status_code == 404:
                logger.warning(f"Transcript not found for {video_id} (404)")
                return None
            elif response.status_code == 422:
                logger.error(f"Invalid video ID: {video_id}")
                return None
            else:
                logger.error(f"API Error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling TranscriptAPI: {e}")
            return None
            
    def check_balance(self):
        """Optional: Check credit balance if endpoint exists (placeholder)"""
        pass
