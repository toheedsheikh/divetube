"""
Video scraper module for extracting YouTube video metadata.
Uses yt-dlp to fetch video information from a channel.

Implements:
- Robust video ID extraction with extract_flat=True
- Per-video metadata fetching for reliable stats
- Full description storage (truncate at export layer)
- Complete duration format storage (both seconds and HH:MM:SS)
- Per-video error isolation and retry handling
- Lossy-free data storage (raw + formatted fields)
"""

from datetime import datetime
from typing import Dict, List, Optional, Tuple
import yt_dlp
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class VideoScraper:
    """
    Scrapes YouTube video information using yt-dlp.
    Extracts video metadata, statistics, and engagement metrics with robust error handling.
    """
    
    def __init__(self, max_videos: Optional[int] = None, retries: int = 3):
        """
        Initialize the video scraper with yt-dlp configuration.
        
        Args:
            max_videos (Optional[int]): Maximum number of videos to scrape (None = all)
            retries (int): Number of retries per video on failure
        """
        self.max_videos = max_videos
        self.retries = retries
        self.failed_videos = []
        
        # Options for extracting video IDs (flat extraction)
        self.ydl_opts_flat = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,  # Only extract IDs and basic info
            'skip_download': True,
            'socket_timeout': 30,
        }
        
        # Options for fetching full video details
        self.ydl_opts_full = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,  # Get full metadata
            'skip_download': True,
            'socket_timeout': 30,
            'noplaylist': True,  # Don't try to process as playlist
            'check_formats': False,  # Don't check format availability
        }
    
    def resolve_channel(self, channel_input: str) -> str:
        """
        Resolve channel input to standard URL format.
        
        Args:
            channel_input (str): Channel URL, handle, or ID
            
        Returns:
            str: Resolved channel URL
        """
        # Handle @handle format (strip @ if present, add back for URL)
        if channel_input.startswith('@'):
            return f"https://www.youtube.com/{channel_input}"
        
        # Handle full URL
        if channel_input.startswith('http'):
            return channel_input
        
        # Handle channel ID
        if channel_input.startswith('UC'):
            return f"https://www.youtube.com/channel/{channel_input}"
        
        # Assume it's a handle without @
        return f"https://www.youtube.com/@{channel_input}"
    
    def get_uploads_playlist(self, channel_url: str) -> str:
        """
        Get the uploads playlist URL from a channel.
        For @handle URLs, construct directly without fetching.
        
        Args:
            channel_url (str): Channel URL
            
        Returns:
            str: Uploads playlist URL
        """
        logger.debug(f"Resolving uploads playlist for {channel_url}...")
        
        try:
            # If it's a @handle URL, we can construct the uploads playlist directly
            # without needing to fetch channel metadata
            if '@' in channel_url:
                # Extract handle from https://www.youtube.com/@channelname
                handle = channel_url.split('@')[1].strip('/')
                logger.debug(f"Extracted handle: {handle}")
                # Return the uploads playlist URL for the handle
                # YouTube will redirect to the actual playlist
                uploads_url = f"https://www.youtube.com/@{handle}/videos"
                logger.debug(f"Constructed uploads URL: {uploads_url}")
                return uploads_url
            
            # For channel IDs (UC...), construct the UU... playlist URL
            if '/channel/' in channel_url:
                channel_id = channel_url.split('/channel/')[-1].split('?')[0]
                if channel_id.startswith('UC'):
                    playlist_id = 'UU' + channel_id[2:]
                    playlist_url = f"https://www.youtube.com/playlist?list={playlist_id}"
                    logger.debug(f"Resolved uploads playlist: {playlist_url}")
                    return playlist_url
            
            logger.error(f"Unable to resolve uploads playlist from: {channel_url}")
            raise ValueError(f"Unable to construct playlist URL from {channel_url}")
                
        except Exception as e:
            logger.error(f"Error resolving uploads playlist: {e}")
            raise
    
    def scrape_playlist_video_ids(self, playlist_url: str) -> List[str]:
        """
        Extract video IDs from uploads playlist using fast flat extraction.
        
        Args:
            playlist_url (str): URL of uploads playlist
            
        Returns:
            List[str]: List of video IDs
        """
        logger.info(f"Extracting video IDs from playlist...")
        video_ids = []
        
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts_flat) as ydl:
                info = ydl.extract_info(playlist_url, download=False)
                
                entries = info.get('entries', [])
                logger.info(f"Found {len(entries)} entries in playlist")
                
                # Extract video IDs
                for entry in entries:
                    if self.max_videos and len(video_ids) >= self.max_videos:
                        logger.info(f"Reached max videos limit ({self.max_videos})")
                        break
                    
                    video_id = entry.get('id')
                    if video_id:
                        video_ids.append(video_id)
                
                logger.info(f"Extracted {len(video_ids)} video IDs")
                return video_ids
                
        except Exception as e:
            logger.error(f"Error extracting video IDs: {e}")
            raise
    
    def format_duration(self, duration_seconds: Optional[int]) -> str:
        """
        Format duration as HH:MM:SS or MM:SS.
        
        Args:
            duration_seconds (Optional[int]): Duration in seconds
            
        Returns:
            str: Formatted duration string
        """
        if not duration_seconds:
            return "N/A"
        
        hours = duration_seconds // 3600
        minutes = (duration_seconds % 3600) // 60
        seconds = duration_seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"
    
    def format_count(self, count: Optional[int]) -> str:
        """
        Format count as human-readable string (e.g., 1234 -> "1.2k").
        
        Args:
            count (Optional[int]): Number to format
            
        Returns:
            str: Formatted count string
        """
        if count is None or count == 0:
            return "0"
        
        if count >= 1_000_000:
            return f"{count / 1_000_000:.1f}M"
        elif count >= 1_000:
            return f"{count / 1_000:.0f}k"
        
        return str(int(count))
    
    def parse_upload_date(self, upload_date_str: str) -> Tuple[str, str]:
        """
        Parse upload date in YYYYMMDD format to both raw and formatted versions.
        
        Args:
            upload_date_str (str): Date string in YYYYMMDD format
            
        Returns:
            Tuple[str, str]: (raw_date, formatted_date)
        """
        if not upload_date_str:
            return "Unknown", "Unknown"
        
        try:
            date_obj = datetime.strptime(upload_date_str, "%Y%m%d")
            formatted = date_obj.strftime("%Y-%m-%d")
            return upload_date_str, formatted
        except (ValueError, TypeError):
            logger.warning(f"Could not parse upload date: {upload_date_str}")
            return upload_date_str, "Unknown"
    
    def parse_video_info(self, video_info: Dict) -> Dict:
        """
        Parse video information from yt-dlp output.
        Stores both raw and formatted values to prevent data loss.
        Uses uppercase keys for Excel export compatibility.
        
        Args:
            video_info (Dict): Raw video info from yt-dlp
            
        Returns:
            Dict: Parsed video information with formatted fields and raw data
        """
        # Extract fields with defaults
        video_id = video_info.get('id', 'N/A')
        title = video_info.get('title', 'Unknown Title')
        description = video_info.get('description', '')  # Full description (truncate at export)
        
        view_count = video_info.get('view_count', 0)
        like_count = video_info.get('like_count', 0)
        comment_count = video_info.get('comment_count', 0)
        duration_seconds = video_info.get('duration', 0)
        upload_date_raw_str = video_info.get('upload_date', '')
        
        # Parse dates and format values
        upload_date_raw, upload_date_formatted = self.parse_upload_date(upload_date_raw_str)
        duration_display = self.format_duration(duration_seconds)
        
        # Store both raw and formatted fields (lossy-free storage)
        # Use Excel-compatible column names
        return {
            'Video ID': video_id,
            'Video Title': title,
            'Video Description': description,  # Full description stored
            'View Count': self.format_count(view_count),
            'View Count Raw': view_count,
            'Like Count': self.format_count(like_count),
            'Like Count Raw': like_count,
            'Comment Count': self.format_count(comment_count),
            'Comment Count Raw': comment_count,
            'Duration': duration_display,
            'Duration Seconds': duration_seconds,
            'Upload Date': upload_date_formatted,
            'Upload Date Raw': upload_date_raw,
        }
    
    def scrape_video_details(self, video_id: str, attempt: int = 1) -> Optional[Dict]:
        """
        Fetch full metadata for a single video with retry logic.
        
        Args:
            video_id (str): YouTube video ID
            attempt (int): Current attempt number (internal)
            
        Returns:
            Optional[Dict]: Parsed video info, or None if failed after retries
        """
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts_full) as ydl:
                video_info = ydl.extract_info(video_url, download=False)
                # Handle case where extract_info returns a list (shouldn't happen with single video)
                if isinstance(video_info, list):
                    video_info = video_info[0] if video_info else {}
                parsed = self.parse_video_info(video_info)
                video_title = parsed.get('Video Title', 'Unknown')
                logger.debug(f"Fetched video details: {video_title}")
                return parsed
                
        except Exception as e:
            if attempt < self.retries:
                logger.warning(f"Error fetching {video_id} (attempt {attempt}/{self.retries}): {e}")
                return self.scrape_video_details(video_id, attempt + 1)
            else:
                logger.error(f"Failed to fetch video {video_id} after {self.retries} attempts: {e}")
                self.failed_videos.append({
                    'video_id': video_id,
                    'error': str(e),
                    'attempts': self.retries
                })
                return None
    
    def scrape_channel_videos(self, channel_url: str) -> List[Dict]:
        """
        Scrape all videos from a YouTube channel using two-phase extraction:
        Phase 1: Fast ID extraction with extract_flat=True
        Phase 2: Per-video detailed metadata fetch with extract_flat=False and retry logic
        
        Args:
            channel_url (str): YouTube channel URL or handle
            
        Returns:
            List[Dict]: List of parsed video information
        """
        videos = []
        
        try:
            # Phase 1: Resolve channel and extract video IDs (fast)
            logger.info(f"Phase 1: Resolving channel {channel_url}...")
            resolved_url = self.resolve_channel(channel_url)
            
            logger.info("Phase 1: Getting uploads playlist...")
            playlist_url = self.get_uploads_playlist(resolved_url)
            
            logger.info("Phase 1: Extracting video IDs...")
            video_ids = self.scrape_playlist_video_ids(playlist_url)
            
            if not video_ids:
                logger.warning("No videos found in channel")
                return videos
            
            # Phase 2: Fetch detailed metadata for each video (with error isolation and retry)
            logger.info(f"Phase 2: Fetching detailed metadata for {len(video_ids)} videos...")
            
            for idx, video_id in enumerate(video_ids, 1):
                logger.info(f"[{idx}/{len(video_ids)}] Fetching video {video_id}...")
                
                # Per-video try/except for error isolation
                try:
                    video_info = self.scrape_video_details(video_id)
                    
                    if video_info:
                        videos.append(video_info)
                        logger.info(f"[{idx}/{len(video_ids)}] Fetched: {video_info.get('Video Title', 'Unknown')}")
                    else:
                        logger.warning(f"[{idx}/{len(video_ids)}] Skipped {video_id} (failed after retries)")
                    
                except Exception as e:
                    logger.error(f"[{idx}/{len(video_ids)}] Unexpected error for {video_id}: {e}")
                    self.failed_videos.append({
                        'video_id': video_id,
                        'error': str(e),
                        'attempts': self.retries
                    })
                    continue
            
            logger.info(f"Completed scraping: {len(videos)} videos fetched, {len(self.failed_videos)} failed")
            
            return videos
            
        except Exception as e:
            logger.error(f"Fatal error scraping channel videos: {e}")
            raise
