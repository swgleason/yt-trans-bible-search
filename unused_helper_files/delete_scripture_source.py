import sys
import os
import json

connection_file_path = "/opt/yt-trans-bible-search/www/data/scripture_connections.json"

def load_existing_data(filename):
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {filename} contains invalid JSON. Starting with empty data.")
    else:
        print(f"Info: {filename} does not exist. Starting with empty data.")
    return {}

def save_to_json(data, filename):
    try:
        with open(filename, 'w') as f:
            json.dump(data, f)
    except IOError as e:
        print(f"An IOError occurred: {e}")
    except TypeError as e:
        print(f"A TypeError occurred: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def remove_source_by_youtube_id(data, youtube_id):
    if 'sources' not in data:
        print("No sources found in the data.")
        return data

    sources = data['sources']
    data['sources'] = [source for source in sources if not (source['type'] == 'youtube' and source['id'] == youtube_id)]
    
    return data

def process_verse_and_youtube(data, verse, youtube_id, file_path):
    data[verse] = remove_source_by_youtube_id(data[verse], youtube_id)
    save_to_json(data, file_path)
    print(f"Removed source {youtube_id} from {verse}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Error: Incorrect number of arguments.")
        print("Usage: script.py <bible_verse_reference> <youtube_id>")
        sys.exit(1)

    bible_verse_reference = sys.argv[1]
    youtube_id = sys.argv[2]

    data = load_existing_data(connection_file_path)

    process_verse_and_youtube(data, bible_verse_reference, youtube_id, connection_file_path)
