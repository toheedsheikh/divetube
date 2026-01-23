import pandas as pd
import json
from pathlib import Path
from openpyxl.styles import PatternFill, Font, Border, Side

xlsx_path = Path("data/videos/Starter Story_videos.xlsx")
jsonl_path = Path("data/videos/Starter Story_transcripts_partial.jsonl")
output_path = Path("data/videos/Starter Story_transcripts.xlsx")

def align_and_save():
    print(f"Reading Master Video List from: {xlsx_path.name}")
    try:
        # Load the master list (Source of Truth for Order)
        df_master = pd.read_excel(xlsx_path, sheet_name='Videos')
        # We only really need the Video ID to maintain order, but keeping Title helps verification
        df_order = df_master[['Video ID', 'Video Title']].copy()
        df_order['Video ID'] = df_order['Video ID'].astype(str).str.strip()
    except Exception as e:
        print(f"Error reading video list: {e}")
        return

    print(f"Reading Transcripts from: {jsonl_path.name}")
    transcripts_data = []
    if jsonl_path.exists():
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    try:
                        data = json.loads(line)
                        transcripts_data.append(data)
                    except:
                        pass
    else:
        print("JSONL file not found!")
        return

    df_transcripts = pd.DataFrame(transcripts_data)
    if not df_transcripts.empty and 'Video ID' in df_transcripts.columns:
        df_transcripts['Video ID'] = df_transcripts['Video ID'].astype(str).str.strip()
    
    # Merge: Left join on Master list to preserve Master order
    # Suffixes handles column name collisions if any (though we expect clean data)
    print("Aligning data...")
    df_aligned = pd.merge(df_order, df_transcripts, on='Video ID', how='left', suffixes=('', '_fetched'))
    
    # Clean up duplicate columns if title exists in both (prefer master title)
    if 'Video Title_fetched' in df_aligned.columns:
        df_aligned.drop(columns=['Video Title_fetched'], inplace=True)

    # Columns to prioritize in output order
    # Include all keys from JSONL + Master columns
    cols = ['Video ID', 'Video Title', 'Transcript', 'Transcript Language', 
            'Transcript Word Count', 'Transcript Length', 'Scraped Date', 'Scraped Time']
    
    # Add any other extra columns found in JSONL
    existing_cols = df_aligned.columns.tolist()
    final_cols = [c for c in cols if c in existing_cols] + [c for c in existing_cols if c not in cols]
    
    df_final = df_aligned[final_cols]

    print(f"Saving {len(df_final)} rows to: {output_path.name}")
    
    # Save with formatting
    item_count = len(df_final)
    missing_count = df_final['Transcript'].isna().sum()
    
    try:
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df_final.to_excel(writer, sheet_name='Transcripts', index=False)
            workbook = writer.book
            worksheet = writer.sheets['Transcripts']
            _apply_formatting(workbook, worksheet)
            
        print("Success! File saved.")
        print(f"Total Videos: {item_count}")
        print(f"Transcripts Found: {item_count - missing_count}")
        print(f"Missing Transcripts: {missing_count}")
        
    except Exception as e:
        print(f"Error saving Excel: {e}")

def _apply_formatting(workbook, worksheet):
    # (Reuse the nice formatting logic)
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        
    # Auto-width (simple)
    for col in worksheet.columns:
        col_letter = col[0].column_letter
        worksheet.column_dimensions[col_letter].width = 20
    
    # Make Transcript column wider
    # Find transcript column index
    header_row = [cell.value for cell in worksheet[1]]
    if 'Transcript' in header_row:
        idx = header_row.index('Transcript') + 1
        col_letter = worksheet.cell(row=1, column=idx).column_letter
        worksheet.column_dimensions[col_letter].width = 80

if __name__ == "__main__":
    align_and_save()
