import json
import os
import sys
import subprocess
import time
import random
from xref_json import get_verse_details, process_json_files

def search_bible(text):
    try:
        result = subprocess.run([sys.executable, 'search_google_for_bible_reference.py', text], capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error calling search_google_for_bible_reference.py: {e}")
        return "No reference found"

def find_excerpts_for_verse(verse, verse_data_folder, youtube_data_folder):
    # Get the verse details
    verse_data = get_verse_details(verse, verse_data_folder)
    
    if not verse_data:
        return {verse: []}
    
    # Get the YouTube IDs for the verse
    youtube_ids = [source['id'] for source in verse_data['sources'] if source['type'] == 'youtube']
    
    excerpts = []
    
    def process_youtube_file(data, file_path):
        nonlocal excerpts
        for youtube_id in youtube_ids:
            if youtube_id in data:
                for excerpt in data[youtube_id]['excerpts']:
                    if verse in excerpt['verses']:
                        excerpt_with_id = excerpt.copy()
                        excerpt_with_id['youtube_id'] = youtube_id
                        excerpts.append(excerpt_with_id)
    
    # Process all YouTube data files
    process_json_files(youtube_data_folder, process_youtube_file)
    
    return {verse: excerpts}

if __name__ == "__main__":
    # Check if the correct number of arguments is provided
    if len(sys.argv) != 2:
        print("Usage: python script_name.py 'Bible Verse'")
        print("Example: python script_name.py 'Leviticus 1:3'")
        sys.exit(1)

    # Get the Bible verse from command line argument
    bible_verse = sys.argv[1]

    # Set the paths for verse data and youtube data
    verse_data_folder = "./www/data/verse_details"
    youtube_data_folder = "./www/data/youtube_details"

    # Find excerpts for the given verse
    result = find_excerpts_for_verse(bible_verse, verse_data_folder, youtube_data_folder)

    # Print each excerpt's transcript (or other relevant information)
    for i, excerpt in enumerate(result[bible_verse], 1):
        if i > 10:
            break
        result = search_bible(excerpt['transcript'])
        print(f"Transcript: {excerpt['transcript']}")
        print(f"Reference: {result}")
        pause_duration = random.uniform(3, 7)
        time.sleep(pause_duration)
