"""
Excel handler module for saving channel and video data to Excel files.
Provides formatting and styling options.
"""

from pathlib import Path
from typing import List, Dict
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from src.utils.logger import setup_logger
from src.utils.config import CHANNEL_INFO_DIR, VIDEOS_DIR

logger = setup_logger(__name__)


class ExcelHandler:
    """
    Handles saving data to Excel files with formatting and styling.
    """
    
    # Define colors for styling
    HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    HEADER_FONT = Font(bold=True, color="FFFFFF", size=12)
    BORDER = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    @staticmethod
    def save_channel_info(channel_data: Dict, filename: str = None) -> Path:
        """
        Save channel information to an Excel file.
        
        Args:
            channel_data (Dict): Channel information dictionary
            filename (str): Output filename (optional, auto-generated if not provided)
            
        Returns:
            Path: Path to the saved Excel file
        """
        try:
            if not filename:
                channel_name = channel_data.get('Channel Name', 'channel').replace('/', '_')
                filename = f"{channel_name}_info.xlsx"
            
            output_path = CHANNEL_INFO_DIR / filename
            
            # Create DataFrame with channel data as a single row
            df = pd.DataFrame([channel_data])
            
            # Save to Excel
            df.to_excel(output_path, index=False, sheet_name='Channel Info', engine='openpyxl')
            
            # Apply formatting
            ExcelHandler._apply_formatting(output_path, len(df.columns))
            
            logger.info(f"Channel info saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving channel info to Excel: {str(e)}")
            raise
    
    @staticmethod
    def save_channel_info_batch(channel_list: List[Dict], filename: str = "all_channels.xlsx") -> Path:
        """
        Save multiple channels to a single Excel file.
        
        Args:
            channel_list (List[Dict]): List of channel information dictionaries
            filename (str): Output filename
            
        Returns:
            Path: Path to the saved Excel file
        """
        try:
            output_path = CHANNEL_INFO_DIR / filename
            
            # Create DataFrame from list of channels
            df = pd.DataFrame(channel_list)
            
            # Save to Excel
            df.to_excel(output_path, index=False, sheet_name='Channels', engine='openpyxl')
            
            # Apply formatting
            ExcelHandler._apply_formatting(output_path, len(df.columns))
            
            logger.info(f"Batch channel info saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving batch channel info to Excel: {str(e)}")
            raise
    
    @staticmethod
    def save_video_list(video_list: List[Dict], channel_name: str, filename: str = None) -> Path:
        """
        Save video list to an Excel file.
        
        Args:
            video_list (List[Dict]): List of video information dictionaries
            channel_name (str): Channel name for organization
            filename (str): Output filename (optional)
            
        Returns:
            Path: Path to the saved Excel file
        """
        try:
            # Handle case where channel_name is a list or other non-string type
            if isinstance(channel_name, list):
                channel_name = channel_name[0] if channel_name else 'Channel'
            channel_name = str(channel_name) if channel_name else 'Channel'
            
            if not filename:
                safe_channel_name = channel_name.replace('/', '_')
                filename = f"{safe_channel_name}_videos.xlsx"
            
            output_path = VIDEOS_DIR / filename
            
            # Create DataFrame - handle edge cases
            if not video_list:
                logger.warning("Empty video list, creating empty DataFrame")
                df = pd.DataFrame()
            elif isinstance(video_list, list) and all(isinstance(item, dict) for item in video_list):
                df = pd.DataFrame(video_list)
            else:
                logger.error(f"Invalid video_list structure: type={type(video_list)}, first item type={type(video_list[0]) if video_list else 'N/A'}")
                raise ValueError(f"video_list must be a list of dictionaries, got {type(video_list)}")
            
            # Save to Excel
            df.to_excel(output_path, index=False, sheet_name='Videos', engine='openpyxl')
            
            # Apply formatting and auto-fit columns
            ExcelHandler._apply_formatting(output_path, len(df.columns), auto_fit=True)
            
            logger.info(f"Video list saved to: {output_path} ({len(video_list)} videos)")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving video list to Excel: {str(e)}")
            raise
    
    @staticmethod
    def _apply_formatting(file_path: Path, num_columns: int, auto_fit: bool = False) -> None:
        """
        Apply formatting to Excel file (headers, borders, alignment).
        
        Args:
            file_path (Path): Path to Excel file
            num_columns (int): Number of columns to format
            auto_fit (bool): Whether to auto-fit column widths
        """
        try:
            workbook = load_workbook(file_path)
            worksheet = workbook.active
            
            # Format header row
            for col_num in range(1, num_columns + 1):
                cell = worksheet.cell(row=1, column=col_num)
                cell.fill = ExcelHandler.HEADER_FILL
                cell.font = ExcelHandler.HEADER_FONT
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                cell.border = ExcelHandler.BORDER
            
            # Format data rows and apply borders
            for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, 
                                          min_col=1, max_col=num_columns):
                for cell in row:
                    cell.border = ExcelHandler.BORDER
                    cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            
            # Auto-fit column widths
            if auto_fit:
                for col_num, column in enumerate(worksheet.columns, 1):
                    max_length = 0
                    column_letter = worksheet.cell(row=1, column=col_num).column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)  # Cap at 50 for readability
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            else:
                # Set default column width
                for col_num in range(1, num_columns + 1):
                    column_letter = worksheet.cell(row=1, column=col_num).column_letter
                    worksheet.column_dimensions[column_letter].width = 20
            
            # Set row height for header
            worksheet.row_dimensions[1].height = 25
            
            workbook.save(file_path)
            
        except Exception as e:
            logger.error(f"Error applying Excel formatting: {str(e)}")
            raise
