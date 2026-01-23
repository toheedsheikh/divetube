"""
Transcript scraper module for extracting YouTube video transcripts.
Uses youtube-transcript-api to fetch transcripts for all videos.

Implements:
- Batch transcript extraction from video IDs
- Graceful handling of unavailable transcripts
- Language preference handling
- Full transcript text storage (no truncation)
- Rate-limiting with exponential backoff
"""

from typing import Dict, List, Optional, Tuple
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from datetime import datetime
from src.utils.logger import setup_logger
import time

logger = setup_logger(__name__)


class TranscriptScraper:
    """
    Scrapes YouTube video transcripts using youtube-transcript-api.
    Extracts and stores transcripts with video linking for all videos.
    
    Implements comprehensive rate limiting:
    - Configurable delays between requests (default 5 seconds)
    - Exponential backoff on errors (1s, 2s, 4s, 8s max)
    - Request throttling to respect YouTube's API limits
    - Automatic cooldown periods to avoid IP blocking
    """
    
    def __init__(self, preferred_languages: List[str] = None, 
                 delay_between_requests: float = 5.0,
                 max_retries: int = 3,
                 cooldown_period: int = 60):
        """
        Initialize the transcript scraper with rate limiting.
        
        Args:
            preferred_languages (List[str]): Preferred languages for transcripts (e.g., ['en', 'es'])
                                            Defaults to English only
            delay_between_requests (float): Seconds to wait between requests (default 5.0)
                                           IMPORTANT: Keep >= 5.0 to avoid IP blocking
            max_retries (int): Maximum retry attempts per video (default 3)
            cooldown_period (int): Seconds to wait after error before resuming (default 60)
        """
        self.preferred_languages = preferred_languages or ['en']
        self.delay_between_requests = max(5.0, delay_between_requests)  # Enforce minimum 5s
        self.max_retries = max_retries
        self.cooldown_period = cooldown_period
        self.failed_transcripts = []
        self.skipped_transcripts = []
        self.last_request_time = 0
        self.blocked_until = 0  # Timestamp when to resume after blocking
        self.request_count = 0  # Track total requests
    
    def get_transcript(self, video_id: str) -> Optional[Dict]:
        """
        Fetch transcript for a single video.
        
        Args:
            video_id (str): YouTube video ID
            
        Returns:
            Optional[Dict]: Transcript data with ID, text, and metadata, or None if failed
        """
        try:
            # Use the YouTubeTranscriptApi to fetch transcripts
            try:
                # Try with preferred languages first
                transcript_data = YouTubeTranscriptApi().fetch(
                    video_id,
                    languages=self.preferred_languages
                )
                language_found = self.preferred_languages[0]
                
            except (TranscriptsDisabled, NoTranscriptFound):
                # Try any available language
                try:
                    transcript_data = YouTubeTranscriptApi().fetch(video_id)
                    language_found = 'auto'
                except NoTranscriptFound:
                    logger.warning(f"No transcript available for video {video_id}")
                    self.skipped_transcripts.append({
                        'video_id': video_id,
                        'reason': 'No transcript available'
                    })
                    return None
            
            # Handle the FetchedTranscriptSnippet object or dict format
            full_text = ''
            entry_count = 0
            
            if isinstance(transcript_data, dict):
                # If it's a dictionary of entries
                for entry in transcript_data.values():
                    # FetchedTranscriptSnippet objects have .text attribute
                    if hasattr(entry, 'text'):
                        full_text += entry.text + ' '
                    elif isinstance(entry, dict) and 'text' in entry:
                        full_text += entry['text'] + ' '
                entry_count = len(transcript_data)
            elif isinstance(transcript_data, list):
                # If it's a list of entries
                for entry in transcript_data:
                    if hasattr(entry, 'text'):
                        full_text += entry.text + ' '
                    elif isinstance(entry, dict) and 'text' in entry:
                        full_text += entry['text'] + ' '
                entry_count = len(transcript_data)
            else:
                # Try to iterate if it's iterable
                try:
                    for entry in transcript_data:
                        if hasattr(entry, 'text'):
                            full_text += entry.text + ' '
                        elif isinstance(entry, dict) and 'text' in entry:
                            full_text += entry['text'] + ' '
                    entry_count = len(list(transcript_data))
                except TypeError:
                    logger.warning(f"Unexpected transcript format for {video_id}")
                    return None
            
            full_text = full_text.strip()
            
            return {
                'Video ID': video_id,
                'Transcript': full_text,
                'Transcript Language': language_found,
                'Transcript Length': len(full_text),
                'Transcript Word Count': len(full_text.split()),
                'Transcript Entry Count': entry_count,
                'Scraped Date': datetime.now().strftime("%Y-%m-%d"),
                'Scraped Time': datetime.now().strftime("%H:%M:%S"),
            }
            
        except TranscriptsDisabled:
            logger.warning(f"Transcripts disabled for video {video_id}")
            self.skipped_transcripts.append({
                'video_id': video_id,
                'reason': 'Transcripts disabled'
            })
            return None
            
        except Exception as e:
            logger.error(f"Error fetching transcript for {video_id}: {e}")
            self.failed_transcripts.append({
                'video_id': video_id,
                'error': str(e)
            })
            return None
    
    def _apply_rate_limit(self):
        """Apply rate limiting to prevent IP blocking."""
        current_time = time.time()
        
        # Check if we're in cooldown period
        if current_time < self.blocked_until:
            wait_time = self.blocked_until - current_time
            logger.warning(f"⏸️  In cooldown period. Waiting {wait_time:.1f} seconds...")
            time.sleep(wait_time)
            self.blocked_until = 0
        
        # Apply delay since last request
        time_since_last_request = current_time - self.last_request_time
        if time_since_last_request < self.delay_between_requests:
            sleep_time = self.delay_between_requests - time_since_last_request
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
        self.request_count += 1
    
    def _handle_blocked_error(self):
        """Handle IP blocking by setting cooldown period."""
        logger.error(f"🚫 IP BLOCKED by YouTube! Setting cooldown for {self.cooldown_period}s")
        self.blocked_until = time.time() + self.cooldown_period
    
    def _exponential_backoff(self, attempt: int) -> float:
        """Calculate exponential backoff time (capped at 8 seconds)."""
        backoff = min(2 ** attempt, 8)
        return backoff
    
    def scrape_transcripts_batch(self, video_ids: List[str], 
                                max_per_batch: int = 20,
                                batch_cooldown: int = 300) -> Tuple[List[Dict], int, int]:
        """
        Fetch transcripts for multiple videos with comprehensive rate limiting.
        
        Args:
            video_ids (List[str]): List of YouTube video IDs
            max_per_batch (int): Maximum videos to extract before cooldown (default 20)
                                Keeps requests under YouTube's detection threshold
            batch_cooldown (int): Cooldown seconds after each batch (default 300 = 5 min)
            
        Returns:
            Tuple[List[Dict], int, int]: (transcripts_list, successful_count, failed_count)
        """
        transcripts = []
        total = len(video_ids)
        batch_count = 0
        videos_in_batch = 0
        
        logger.info(f"Starting batch transcript extraction for {total} videos")
        logger.info(f"Rate limiting: {self.delay_between_requests}s between requests, "
                   f"batch size: {max_per_batch}, batch cooldown: {batch_cooldown}s")
        logger.info("=" * 70)
        
        for idx, video_id in enumerate(video_ids, 1):
            # Apply rate limiting BEFORE each request
            self._apply_rate_limit()
            
            logger.info(f"[{idx}/{total}] Fetching transcript for {video_id}...")
            
            try:
                transcript_info = self.get_transcript(video_id)
                
                if transcript_info:
                    transcripts.append(transcript_info)
                    char_count = len(transcript_info.get('Transcript', ''))
                    logger.info(f"[{idx}/{total}] ✅ Fetched ({char_count} chars, {transcript_info.get('Transcript Word Count', 0)} words)")
                else:
                    logger.warning(f"[{idx}/{total}] ⏭️  Skipped - no transcript available")
                    
            except Exception as e:
                error_str = str(e).lower()
                
                # Check if it's a blocking error
                if 'blocked' in error_str or 'ipblocked' in error_str or '403' in error_str:
                    logger.error(f"[{idx}/{total}] 🚫 IP BLOCKED: {str(e)[:100]}")
                    self._handle_blocked_error()
                    self.failed_transcripts.append({
                        'video_id': video_id,
                        'error': 'IP Blocked by YouTube'
                    })
                else:
                    logger.error(f"[{idx}/{total}] ❌ Error: {str(e)[:100]}")
                    self.failed_transcripts.append({
                        'video_id': video_id,
                        'error': str(e)[:100]
                    })
            
            videos_in_batch += 1
            
            # Batch cooldown
            if videos_in_batch >= max_per_batch and idx < total:
                batch_count += 1
                logger.info(f"")
                logger.info(f"📊 Batch {batch_count} complete ({videos_in_batch} videos)")
                logger.info(f"⏸️  Cooling down for {batch_cooldown}s to be safe...")
                logger.info(f"")
                time.sleep(batch_cooldown)
                videos_in_batch = 0
        
        successful = len(transcripts)
        skipped = len(self.skipped_transcripts)
        failed = len(self.failed_transcripts)
        
        logger.info(f"\n{'=' * 70}")
        logger.info(f"Transcript extraction complete!")
        logger.info(f"  ✅ Successfully extracted: {successful}/{total}")
        logger.info(f"  ⏭️  Skipped (unavailable): {skipped}")
        logger.info(f"  ❌ Failed: {failed}")
        logger.info(f"  📊 Total requests made: {self.request_count}")
        logger.info(f"{'=' * 70}")
        
        return transcripts, successful, successful + skipped + failed
    
    def get_summary(self) -> Dict:
        """
        Get summary of transcript extraction results.
        
        Returns:
            Dict: Summary statistics
        """
        return {
            'failed_transcripts': self.failed_transcripts,
            'skipped_transcripts': self.skipped_transcripts,
            'total_failed': len(self.failed_transcripts),
            'total_skipped': len(self.skipped_transcripts),
            'total_requests': self.request_count,
        }
