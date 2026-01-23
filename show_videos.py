import openpyxl

# Video data
wb = openpyxl.load_workbook('data/videos/Starter Story_videos.xlsx')
ws = wb.active
headers = [cell.value for cell in ws[1]]
print('VIDEO LIST')
print('='*80)
print(f'Columns: {headers}\n')
print(f'Total rows: {ws.max_row - 1} videos\n')

for row_idx in range(2, min(5, ws.max_row + 1)):  # Show first 3 videos
    print(f'Video {row_idx - 1}:')
    for col_idx, header in enumerate(headers, 1):
        cell_value = ws.cell(row=row_idx, column=col_idx).value
        if header == 'Video Description' and isinstance(cell_value, str):
            if len(cell_value) > 80:
                cell_value = cell_value[:80] + '...'
        print(f'  {header}: {cell_value}')
    print()
