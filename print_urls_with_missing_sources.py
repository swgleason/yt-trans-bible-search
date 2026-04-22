import json
import os

# Paths to the folders
youtube_folder = 'www/data/youtube_details'
bible_folder = 'www/data/verse_details'

# Load JSON files from a folder
def load_json_files(folder_path):
    data = {}
    for filename in os.listdir(folder_path):
        if filename.endswith('.json'):
            with open(os.path.join(folder_path, filename), 'r') as file:
                data.update(json.load(file))
    return data

# Load data from both folders
youtube_data = load_json_files(youtube_folder)
bible_data = load_json_files(bible_folder)

# Track missing sources and unique YouTube URLs
missing_sources = []
missing_count = 0
not_found_count = 0
missing_verses = set()
youtube_urls = set()  # Use a set to avoid duplicate URLs

for youtube_id, youtube_details in youtube_data.items():
    verses = youtube_details.get('verses', [])
    missing_in_current_video = False
    
    for verse in verses:
        # Skip verses that contain a dash (e.g., Proverbs 1:1-2)
        if '-' in verse:
            continue
        if verse in bible_data:
            # Check if the YouTube ID is in the Bible verse sources
            sources = bible_data[verse].get('sources', [])
            if not any(source.get('id') == youtube_id and source.get('type') == 'youtube' for source in sources):
                missing_count += 1
                missing_verses.add(verse)
        else:
            not_found_count += 1
            missing_in_current_video = True
            # print(f"Verse {verse} in YouTube details not found in Bible verse data.")
    
    # If this video has any missing verse sources, add its URL to the set
    if missing_in_current_video:
        youtube_urls.add(f"https://www.youtube.com/watch?v={youtube_id}")

# Output results
if youtube_urls:
    # print("\nYouTube videos with missing verse sources:")
    for url in sorted(youtube_urls):  # Sort URLs for consistent output
        print(url)
    
    # print("\nUnique verses missing YouTube sources:")
    # for verse in sorted(missing_verses):  # Sort verses for consistent output
    #     print(verse)
        
    # print(f"\nTotal missing sources: {missing_count}")
    # print(f"Total not found: {not_found_count}")
    # print(f"Total unique verses missing sources: {len(missing_verses)}")
    # print(f"Total unique YouTube videos with missing sources: {len(youtube_urls)}")
else:
    print("All YouTube sources are correctly referenced in the Bible verse data.")