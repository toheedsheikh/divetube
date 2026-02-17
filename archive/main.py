"""
DiveTube Main Script
Orchestrates the complete scraping pipeline: channel info -> video metadata -> Excel export
"""

import sys
from pathlib import Path
from datetime import datetime
from src.scrapers.channel_scraper import ChannelScraper
from src.scrapers.video_scraper import VideoScraper
from src.storage.excel_handler import ExcelHandler
from src.utils.logger import setup_logger
from src.utils.config import DATA_DIR

logger = setup_logger(__name__)


def print_header(title: str):
    """Print a formatted header."""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def print_section(title: str):
    """Print a formatted section separator."""
    print(f"\n{'-'*80}")
    print(f"  {title}")
    print(f"{'-'*80}\n")


def validate_channel_url(url: str) -> bool:
    """Validate that URL is a YouTube channel."""
    return 'youtube.com' in url or 'youtu.be' in url or '@' in url


def scrape_divetube(channel_url: str, max_videos: int = None, save_channel: bool = True, save_videos: bool = True):
    """
    Complete DiveTube scraping pipeline.
    
    Args:
        channel_url (str): YouTube channel URL or handle
        max_videos (int): Maximum number of videos to scrape (None = all)
        save_channel (bool): Whether to save channel info to Excel
        save_videos (bool): Whether to save video list to Excel
    """
    
    print_header("DiveTube - YouTube Channel & Video Scraper")
    
    # Validate input
    if not validate_channel_url(channel_url):
        print("[ERROR] Invalid YouTube channel URL")
        logger.error(f"Invalid channel URL: {channel_url}")
        return False
    
    try:
        # ==================== STEP 1: Scrape Channel Info ====================
        if save_channel:
            print_section("STEP 1: Scraping Channel Information")
            
            channel_scraper = ChannelScraper()
            channel_data = channel_scraper.scrape_channel(channel_url)
            
            if not channel_data:
                print("[ERROR] Failed to scrape channel information")
                logger.error("Channel scraping failed")
                return False
            
            channel_name = channel_data.get('Channel Name', 'Unknown')
            subscribers = channel_data.get('Subscriber Count', 'N/A')
            
            print(f"[OK] Channel: {channel_name}")
            print(f"[OK] Subscribers: {subscribers}")
            print(f"[OK] Description: {channel_data.get('Description', 'N/A')[:70]}...")
            
            # Save channel info to Excel
            print_section("Saving Channel Information")
            ExcelHandler.save_channel_info(channel_data)
            print(f"[OK] Channel info saved: {channel_name}_info.xlsx")
        else:
            print_section("Skipping Channel Information (--no-channel flag)")
            channel_name = "Channel"
        
        # ==================== STEP 2: Scrape Videos ====================
        if save_videos:
            print_section("STEP 2: Scraping Video Metadata")
            
            video_scraper = VideoScraper(max_videos=max_videos)
            video_list = video_scraper.scrape_channel_videos(channel_url)
            
            if not video_list:
                print("[WARNING] No videos found or scraping failed")
                logger.warning("No videos scraped")
                return True  # Channel scraping was successful
            
            print(f"[OK] Scraped {len(video_list)} videos")
            print(f"[WARNING] Failed videos: {len(video_scraper.failed_videos)}")
            
            # Display sample videos
            print("\nSample Videos (first 3):")
            for i, video in enumerate(video_list[:3], 1):
                title = video.get('Video Title', 'N/A')[:60]
                views = video.get('View Count', 'N/A')
                likes = video.get('Like Count', 'N/A')
                duration = video.get('Duration', 'N/A')
                print(f"  {i}. {title}")
                print(f"     Views: {views} | Likes: {likes} | Duration: {duration}")
            
            if len(video_list) > 3:
                print(f"  ... and {len(video_list) - 3} more videos")
            
            # Save videos to Excel
            print_section("Saving Video Metadata")
            ExcelHandler.save_video_list(video_list, channel_name)
            print(f"[OK] Video list saved to: {channel_name}_videos.xlsx")
            print(f"[OK] Total videos in file: {len(video_list)}")
        else:
            print_section("Skipping Video Scraping (--no-videos flag)")
        
        # ==================== Summary ====================
        print_section("Summary")
        print(f"[OK] Scraping completed successfully!")
        print(f"[OK] Channel: {channel_name}")
        print(f"[OK] Output directory: {DATA_DIR}")
        print(f"[OK] Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print_header("DiveTube Scraping Complete!")
        
        return True
        
    except Exception as e:
        logger.error(f"Scraping failed with error: {str(e)}")
        print(f"\n[ERROR] {str(e)}")
        return False


def main():
    """Main entry point."""
    
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("\n" + "="*80)
        print("  DiveTube - YouTube Channel & Video Scraper")
        print("="*80)
        print("\nUsage:")
        print("  python main.py <channel_url> [options]\n")
        print("Arguments:")
        print("  channel_url          YouTube channel URL or handle (e.g., @starterstory)\n")
        print("Options:")
        print("  --max-videos N       Maximum number of videos to scrape (default: all)")
        print("  --no-channel         Skip channel information scraping")
        print("  --no-videos          Skip video metadata scraping")
        print("\nExamples:")
        print("  python main.py https://www.youtube.com/@starterstory")
        print("  python main.py @starterstory --max-videos 50")
        print("  python main.py @channel_handle --no-channel")
        print("\n" + "="*80 + "\n")
        return
    
    # Extract arguments
    channel_url = sys.argv[1]
    max_videos = None
    save_channel = True
    save_videos = True
    
    # Parse optional arguments
    for arg in sys.argv[2:]:
        if arg.startswith('--max-videos'):
            try:
                max_videos = int(arg.split('=')[1])
            except (IndexError, ValueError):
                print("[ERROR] Invalid --max-videos argument. Use: --max-videos=N")
                return
        elif arg == '--no-channel':
            save_channel = False
        elif arg == '--no-videos':
            save_videos = False
    
    # Run scraping pipeline
    success = scrape_divetube(
        channel_url=channel_url,
        max_videos=max_videos,
        save_channel=save_channel,
        save_videos=save_videos
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
