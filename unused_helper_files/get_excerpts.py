import json
import os
import sys
from datetime import datetime

def find_excerpts_for_verse(verse, bible_data_file, youtube_data_folder):
    # Load the Bible data
    with open(bible_data_file, 'r') as f:
        bible_data = json.load(f)

    # Check if the verse exists in the Bible data
    if verse not in bible_data:
        return []

    # Get the YouTube IDs for the verse
    youtube_ids = [
        source['id']
        for source in bible_data[verse]['sources']
        if source['type'] == 'youtube'
    ]

    excerpts = []

    # Iterate through YouTube data files
    for filename in os.listdir(youtube_data_folder):
        if filename.endswith('.json'):
            youtube_file_path = os.path.join(youtube_data_folder, filename)
            with open(youtube_file_path, 'r') as f:
                youtube_data = json.load(f)

            # Check each YouTube ID
            for youtube_id in youtube_ids:
                if youtube_id in youtube_data:
                    # Check excerpts for the verse
                    for excerpt in youtube_data[youtube_id]['excerpts']:
                        if verse in excerpt['verses']:
                            # Create a new dictionary with the excerpt data and the YouTube ID
                            excerpt_with_id = {
                                **excerpt,
                                'youtube_id': youtube_id,
                                'youtube_title': youtube_data[youtube_id]['title'],
                                'youtube_channel': youtube_data[youtube_id]['producer'],
                                'youtube_publish_date': youtube_data[youtube_id]['publish_date']
                            }
                            excerpts.append(excerpt_with_id)

    # Sort excerpts by publish date
    excerpts.sort(key=lambda x: datetime.strptime(x['youtube_publish_date'], '%Y-%m-%d'))

    return excerpts

def main():
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No verse specified. Provide the verse reference as a command line argument."
        }, indent=4))
        return

    # Get the Bible verse from the command line argument
    bible_verse = sys.argv[1]

    # Set the paths for bible data and youtube data
    bible_data_file = "scripture_connections.json"
    youtube_data_folder = "www/data/youtube_details"

    # Find excerpts for the given verse
    result = find_excerpts_for_verse(bible_verse, bible_data_file, youtube_data_folder)

    # Print the result as JSON
    print(json.dumps(result, indent=4))

if __name__ == "__main__":
    main()
