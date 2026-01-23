"""
Channel scraper module for extracting YouTube channel information.
Uses yt-dlp to fetch channel metadata.
"""

import re
from datetime import datetime
from typing import Dict, Optional
import yt_dlp
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ChannelScraper:
    """
    Scrapes YouTube channel information using yt-dlp.
    Extracts channel metadata, statistics, and social links.
    """
    
    def __init__(self):
        """Initialize the channel scraper with yt-dlp configuration."""
        self.ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,  # Extract flat - don't process every video
            'skip_download': True,
            'socket_timeout': 30,
            'playlist_items': '1',  # Only extract first video metadata for speed
        }
    
    def extract_channel_url(self, input_url: str) -> Optional[str]:
        """
        Extract and validate YouTube channel URL.
        
        Args:
            input_url (str): YouTube channel URL or handle
            
        Returns:
            Optional[str]: Formatted channel URL
        """
        # Strip @ if already present to avoid double @
        if input_url.startswith('@'):
            input_url = input_url.lstrip('@')
        
        # Handle different YouTube URL formats
        if 'youtube.com' not in input_url and 'youtu.be' not in input_url:
            # Assume it's a channel handle
            input_url = f"https://www.youtube.com/@{input_url}"
        
        if not input_url.startswith('http'):
            input_url = f"https://{input_url}"
        
        logger.info(f"Channel URL: {input_url}")
        return input_url
    
    def parse_channel_info(self, info_dict: Dict) -> Dict:
        """
        Parse channel information from yt-dlp metadata.
        
        Args:
            info_dict (Dict): Channel info dictionary from yt-dlp
            
        Returns:
            Dict: Structured channel information
        """
        try:
            # Extract basic information
            channel_name = info_dict.get('channel') or info_dict.get('uploader', 'N/A')
            channel_id = info_dict.get('channel_id', 'N/A')
            channel_url = info_dict.get('channel_url') or info_dict.get('uploader_url', 'N/A')
            
            description = info_dict.get('description', 'N/A')
            
            # Extract statistics - handle None values
            subscriber_count = info_dict.get('channel_follower_count') or 0
            
            # Try to get video count from multiple sources
            video_count = info_dict.get('video_count')
            if not video_count:
                # If video_count not available, try playlist_count
                video_count = info_dict.get('playlist_count') or 0
            
            view_count = info_dict.get('view_count') or 0
            
            # Format subscriber count (convert to string with K/M suffix if needed)
            subscriber_str = self._format_count(subscriber_count)
            
            # Try to extract join date if available
            join_date = self._extract_join_date(info_dict)
            
            # Extract social links (if available in description or channel info)
            social_links = self._extract_social_links(info_dict, description)
            
            channel_data = {
                'Channel Name': channel_name,
                'Channel ID': channel_id,
                'Description': description,
                'Subscriber Count': subscriber_str,
                'Subscriber Count (Raw)': subscriber_count,
                'Video Count': video_count,
                'Total Views': self._format_count(view_count) if view_count else 'N/A',
                'Total Views (Raw)': view_count,
                'Joined Date': join_date,
                'Channel URL': channel_url,
                'Profile URL': channel_url,
                'Email': social_links.get('email', 'N/A'),
                'Website': social_links.get('website', 'N/A'),
                'Instagram': social_links.get('instagram', 'N/A'),
                'Twitter': social_links.get('twitter', 'N/A'),
                'YouTube': social_links.get('youtube', 'N/A'),
                'Scraped Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            logger.info(f"Extracted channel: {channel_name} ({subscriber_str} subscribers, {video_count} videos)")
            return channel_data
            
        except Exception as e:
            logger.error(f"Error parsing channel info: {str(e)}")
            return {}
    
    def scrape_channel(self, channel_url: str) -> Dict:
        """
        Scrape channel information from a YouTube channel URL.
        
        Args:
            channel_url (str): YouTube channel URL or handle
            
        Returns:
            Dict: Channel information dictionary
        """
        try:
            channel_url = self.extract_channel_url(channel_url)
            if not channel_url:
                logger.error("Invalid channel URL")
                return {}
            
            logger.info(f"Scraping channel: {channel_url}")
            
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info_dict = ydl.extract_info(channel_url, download=False)
            
            # If extract_info returns a playlist, get the first entry for channel info
            if info_dict.get('_type') == 'playlist':
                channel_data = self.parse_channel_info(info_dict)
            else:
                channel_data = self.parse_channel_info(info_dict)
            
            logger.info("Channel scraping completed successfully")
            
            return channel_data
            
        except Exception as e:
            logger.error(f"Error scraping channel: {str(e)}")
            return {}
    
    @staticmethod
    def _format_count(count) -> str:
        """
        Format large numbers with K/M/B suffixes.
        
        Args:
            count: Number to format (can be None, int, or str)
            
        Returns:
            str: Formatted number (e.g., '759k', '1.2M')
        """
        if count is None:
            return '0'
        
        try:
            count = int(count)
        except (ValueError, TypeError):
            return '0'
        
        if count >= 1_000_000_000:
            return f"{count / 1_000_000_000:.1f}B".rstrip('0').rstrip('.')
        elif count >= 1_000_000:
            return f"{count / 1_000_000:.1f}M".rstrip('0').rstrip('.')
        elif count >= 1_000:
            return f"{count / 1_000:.0f}k".rstrip('0').rstrip('.')
        else:
            return str(count)
    
    @staticmethod
    def _extract_join_date(info_dict: Dict) -> str:
        """
        Extract channel join date if available.
        
        Args:
            info_dict (Dict): Channel info dictionary
            
        Returns:
            str: Join date string or 'N/A'
        """
        # Try multiple possible fields
        for field in ['upload_date', 'release_date', 'channel_created_at']:
            if field in info_dict and info_dict[field]:
                date_str = info_dict[field]
                try:
                    # Parse date in YYYYMMDD format
                    if len(date_str) == 8:
                        date_obj = datetime.strptime(date_str, '%Y%m%d')
                        return date_obj.strftime('%d %b %Y')
                except:
                    pass
        
        return 'N/A'
    
    @staticmethod
    def _extract_social_links(info_dict: Dict, description: str) -> Dict:
        """
        Extract social media links and contact info from channel data and description.
        
        Args:
            info_dict (Dict): Channel info dictionary
            description (str): Channel description
            
        Returns:
            Dict: Social links dictionary
        """
        social_links = {
            'email': 'N/A',
            'website': 'N/A',
            'instagram': 'N/A',
            'twitter': 'N/A',
            'youtube': 'N/A'
        }
        
        # Try to extract from external_links if available
        if 'external_links' in info_dict:
            for link in info_dict.get('external_links', []):
                if 'instagram.com' in link:
                    social_links['instagram'] = link
                elif 'twitter.com' in link or 'x.com' in link:
                    social_links['twitter'] = link
                elif 'youtube.com' in link:
                    social_links['youtube'] = link
                else:
                    social_links['website'] = link
        
        # Extract from description using regex
        if description and description != 'N/A':
            # Email pattern
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            email_match = re.search(email_pattern, description)
            if email_match:
                social_links['email'] = email_match.group(0)
            
            # URLs in description
            url_pattern = r'(?:https?://)?(?:www\.)?([a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?)'
            urls = re.findall(url_pattern, description)
            for url in urls:
                if 'instagram.com' in url or 'instagram' in url:
                    social_links['instagram'] = url
                elif 'twitter.com' in url or 'x.com' in url or 'twitter' in url:
                    social_links['twitter'] = url
        
        return social_links
