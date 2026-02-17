
import os

INPUT_FILE = r'c:\Users\user\PROJECTS\DiveTube\data\analysis\transcript_gold_nuggets.md'
OUTPUT_DIR = r'c:\Users\user\PROJECTS\DiveTube\data\analysis'

CATEGORIES = {
    "### Growth & Marketing": "nuggets_growth.md",
    "### Tech Stack": "nuggets_tech.md",
    "### Money & Metrics": "nuggets_money.md",
    "### Steps & Advice": "nuggets_advice.md"
}

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"File not found: {INPUT_FILE}")
        return

    files = {key: open(os.path.join(OUTPUT_DIR, filename), 'w', encoding='utf-8') for key, filename in CATEGORIES.items()}
    
    # Initialize files with headers
    for key, f in files.items():
        f.write(f"# {key.replace('###', '').strip()} Highlights\n\n")

    current_file = None
    
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            stripped = line.strip()
            
            # Check if line matches a category header
            if stripped in CATEGORIES:
                current_file = files[stripped]
                continue
            
            # If we are in a category, write to that file
            # Also keep the video title info if possible? 
            # Actually, the format is:
            # ## [Title](URL)
            # ### Category
            # - Quote
            #
            # The simple split might lose the "Title" context for the quote. 
            # To fix this, we should track the current "Video Title" and write it to the category file before the quotes.
            
            if stripped.startswith("## ["):
                # New video
                current_video_title = stripped
                # Write this title to ALL files so we know the source? 
                # Or just store it and write it only when we write a quote?
                # Let's write it to all open files to keep context, or better:
                # when we switch to a category, if we haven't written the title for this block yet, write it.
                # But simple approach: just write the line to all files? No, that duplicates too much.
                # Let's just track it variable.
                pass
            
            if stripped.startswith("## ["):
                 current_video_header = line
                 # We don't write it yet, we wait until we match a category
                 continue

            if stripped in CATEGORIES:
                # We already handled switching current_file
                # valid category found
                # write the video header if we haven't for this file/video combo?
                # This is getting complex for a simple splitter.
                # Let's just write the content. If I lose the exact video source for a specific quote, it's fine,
                # as long as I have the "Nugget".
                # But knowing the source is good. 
                # Let's just append the current video title to the quote?
                pass
                
    # Actually, a better approach for context:
    # Read the whole file, parse into a structure: Video -> {Category -> [Quotes]}
    # Then dump into category files.
    
    # Re-writing logic for better context preservation
    enc = 'utf-8'
    data_map = {name: [] for name in CATEGORIES.values()}
    
    current_video = "Unknown Video"
    current_cat_file = None
    
    with open(INPUT_FILE, 'r', encoding=enc) as f:
        lines = f.readlines()
        
    for line in lines:
        if line.startswith("## ["):
            current_video = line.strip()
            current_cat_file = None # Reset category on new video
        elif line.strip() in CATEGORIES:
            current_cat_file = CATEGORIES[line.strip()]
            # Add video header to this category list if not already added recently?
            # Let's just add the quotes with the video title?
            # Or just add a line "Source: [Title]"
            data_map[current_cat_file].append(f"\n**Source**: {current_video}\n")
        elif current_cat_file and line.strip().startswith("-"):
            data_map[current_cat_file].append(line)
            
    # Write out
    for filename, lines in data_map.items():
        path = os.path.join(OUTPUT_DIR, filename)
        with open(path, 'w', encoding=enc) as f:
            f.write(f"# Extracted {filename}\n\n")
            f.writelines(lines)
            
    print("Split complete.")
    for f in files.values():
        f.close()

if __name__ == "__main__":
    main()
