"""
Transcript extraction pipeline using TranscriptAPI.com.
Reads video IDs from Excel and fetches transcripts via API.
Saves progress incrementally to prevent data loss.
"""

import pandas as pd
import sys
import time
import os
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Border, Side
from src.scrapers.transcript_api_client import TranscriptApiClient
from src.utils.logger import setup_logger
from src.utils.config import VIDEOS_DIR

logger = setup_logger(__name__)

def extract_transcripts_for_channel(channel_name: str, 
                                   videos_excel_path: str = None):
    """
    Extract transcripts using TranscriptAPI.com with incremental saving.
    """
    
    # Setup paths
    if videos_excel_path is None:
        videos_excel_path = VIDEOS_DIR / f"{channel_name}_videos.xlsx"
    else:
        videos_excel_path = Path(videos_excel_path)
    
    # We use JSONL for robust incremental saving
    # Excel is too heavy/risky for saving loop
    intermediate_path = videos_excel_path.parent / f"{channel_name}_transcripts_partial.jsonl"
    final_output_path = videos_excel_path.parent / f"{channel_name}_transcripts.xlsx"
    
    if not videos_excel_path.exists():
        logger.error(f"Excel file not found: {videos_excel_path}")
        return False
    
    # Initialize API Client
    client = TranscriptApiClient()
    if not client.api_key:
        logger.error("Cannot proceed without API Key. Please set TRANSCRIPT_API_KEY in .env")
        return False

    # Load Videos
    try:
        df_videos = pd.read_excel(videos_excel_path, sheet_name='Videos')
        videos = df_videos.to_dict('records')
        total_videos = len(videos)
        logger.info(f"Loaded {total_videos} videos from {videos_excel_path.name}")
    except Exception as e:
        logger.error(f"Error reading videos Excel: {e}")
        return False

    # Load existing transcripts from JSONL (Resume capability)
    existing_ids = set()
    transcripts_buffer = [] # Store for final excel conversion
    
    if intermediate_path.exists():
        try:
            import json
            with open(intermediate_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        try:
                            t_data = json.loads(line)
                            existing_ids.add(t_data['Video ID'])
                            transcripts_buffer.append(t_data)
                        except:
                            pass
            logger.info(f"Found {len(existing_ids)} existing transcripts in partial file. Resuming...")
        except Exception as e:
            logger.warning(f"Could not read existing partial file: {e}")

    # Processing Loop
    success_count = 0
    fail_count = 0
    skip_count = 0
    
    logger.info("=" * 60)
    logger.info("STARTING TRANSCRIPT EXTRACTION (API MODE)")
    logger.info(f"Saving incrementally to: {intermediate_path.name}")
    logger.info("=" * 60)

    for i, video in enumerate(videos, 1):
        video_id = video.get('Video ID')
        video_title = video.get('Video Title', 'Unknown')
        
        if not video_id:
            continue
            
        if video_id in existing_ids:
            logger.info(f"[{i}/{total_videos}] Skipping {video_id} (Already exists)")
            skip_count += 1
            continue
            
        logger.info(f"[{i}/{total_videos}] Fetching: {video_title[:40]}...")
        
        # API Call
        transcript_data = client.get_transcript(video_id)
        
        if transcript_data:
            # Success
            logger.info(f"   Success! {transcript_data['Transcript Word Count']} words.")
            
            # Enrich with video title
            transcript_data['Video Title'] = video_title
            
            # INCREMENTAL SAVE (JSONL)
            if save_single_transcript_jsonl(transcript_data, intermediate_path):
                existing_ids.add(video_id)
                transcripts_buffer.append(transcript_data)
                success_count += 1
            else:
                logger.error(f"   Failed to save transcript for {video_id}")
        else:
            # Failed
            logger.error(f"   Failed to fetch transcript for {video_id}")
            fail_count += 1
            
        # Optional: Small delay
        time.sleep(1)
    
    logger.info("=" * 60)
    logger.info(f"Verified {len(transcripts_buffer)} total transcripts.")
    logger.info("Converting to Excel...")
    
    # Final Conversion
    save_transcripts_to_excel(transcripts_buffer, final_output_path, channel_name)
    
    logger.info("=" * 60)
    logger.info("EXTRACTION COMPLETE")
    logger.info(f"Success: {success_count}")
    logger.info(f"Failed: {fail_count}")
    logger.info(f"Skipped: {skip_count}")
    logger.info(f"Final file: {final_output_path}")
    logger.info("=" * 60)
    
    return True

def save_single_transcript_jsonl(transcript_data: dict, output_path: Path) -> bool:
    """
    Appends a single transcript to a JSONL file.
    Robust and safe for concurrent/partial writes.
    """
    try:
        import json
        with open(output_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(transcript_data, ensure_ascii=False) + '\n')
        return True
    except Exception as e:
        logger.error(f"CRITICAL: Failed to append to JSONL: {e}")
        return False

def save_transcripts_to_excel(transcripts: list, output_path: Path, channel_name: str):
    """
    Save transcripts to a standalone Excel file with professional formatting.
    
    Args:
        transcripts (list): List of transcript dictionaries
        output_path (Path): Output file path
        channel_name (str): Channel name for file header
    """
    
    if not transcripts:
        logger.warning("No transcripts to save")
        return
    
    try:
        # Create DataFrame
        df = pd.DataFrame(transcripts)
        
        # Reorder columns for better readability
        columns_order = [
            'Video ID',
            'Video Title',
            'Transcript',
            'Transcript Language',
            'Transcript Length',
            'Transcript Word Count',
            'Scraped Date',
            'Scraped Time'
        ]
        df = df[[col for col in columns_order if col in df.columns]]
        
        # Save to Excel
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Transcripts', index=False)
            
            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Transcripts']
        
        # Apply formatting
        _apply_transcript_formatting(workbook, worksheet)
        
        workbook.save(output_path)
        
        logger.info(f"Transcripts saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Error saving transcripts to Excel: {e}")


def _apply_transcript_formatting(workbook, worksheet):
    """
    Apply professional formatting to transcript worksheet.
    
    Args:
        workbook: openpyxl Workbook object
        worksheet: openpyxl Worksheet object
    """
    
    try:
        # Header formatting
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Format header row
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = cell.alignment.copy(horizontal='center', vertical='center', wrap_text=True)
        
        # Format data rows and auto-fit columns
        for row_idx, row in enumerate(worksheet.iter_rows(min_row=2), start=2):
            for col_idx, cell in enumerate(row, start=1):
                cell.border = border
                
                # Special handling for transcript column (wrap text)
                if col_idx == 3:  # Transcript column (approx)
                    cell.alignment = cell.alignment.copy(wrap_text=True)
                    worksheet.column_dimensions[cell.column_letter].width = 80
        
        # Auto-fit other columns
        for col_idx, column in enumerate(worksheet.columns, start=1):
            if col_idx != 3:  # Skip transcript column (already set)
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)  # Cap at 50
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Set row height for header
        worksheet.row_dimensions[1].height = 30
        
    except Exception as e:
        logger.warning(f"Error applying formatting: {e}")

if __name__ == "__main__":
    import dotenv
    dotenv.load_dotenv()
    
    channel = "Starter Story"
    if len(sys.argv) > 1:
        channel = sys.argv[1]
        
    extract_transcripts_for_channel(channel)
