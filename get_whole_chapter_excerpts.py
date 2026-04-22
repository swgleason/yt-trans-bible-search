import os
import json
import re

def find_excerpts_with_verses(folder_path):
    excerpts_with_verses = []

    for file_name in os.listdir(folder_path):
        if file_name.endswith(".json"):
            file_path = os.path.join(folder_path, file_name)
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
                for youtube_id, details in data.items():
                    if 'excerpts' in details:
                        for excerpt in details['excerpts']:
                            for verse in excerpt.get('verses', []):
                                # Check if the verse contains a dash and starts with verse 1
                                if re.match(r".*:\d+.*-\d+", verse):
                                    chapter, verse_range = verse.split(":")
                                    start_verse = verse_range.split("-")[0]
                                    if start_verse.strip() == '1':
                                        # Store the excerpt and the YouTube ID
                                        excerpt_copy = excerpt.copy()
                                        excerpt_copy['youtube_id'] = youtube_id
                                        excerpts_with_verses.append(excerpt_copy)

    return excerpts_with_verses

def print_excerpts(excerpts):
    print(json.dumps(excerpts))

if __name__ == "__main__":
    folder_path = "www/data/youtube_details"  # Replace with the path to your folder
    excerpts_with_verses = find_excerpts_with_verses(folder_path)
    print_excerpts(excerpts_with_verses)
