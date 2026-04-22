import os
import json
from pytube import YouTube
from datetime import datetime

def fetch_publish_date(youtube_id):
    try:
        yt = YouTube(f"https://www.youtube.com/watch?v={youtube_id}")
        return yt.publish_date.strftime('%Y-%m-%d')
    except Exception as e:
        print(f"Error fetching publish date for {youtube_id}: {e}")
        return None

def update_json_files(directory_path):
    for filename in os.listdir(directory_path):
        if filename.endswith('.json'):
            filepath = os.path.join(directory_path, filename)
            with open(filepath, 'r', encoding='utf-8') as file:
                data = json.load(file)

            updated = False

            for youtube_id, details in data.items():
                if 'publish_date' not in details or not details['publish_date']:
                    print(f"Fetching publish date for {youtube_id}...")
                    publish_date = fetch_publish_date(youtube_id)
                    if publish_date:
                        details['publish_date'] = publish_date
                        updated = True

            if updated:
                with open(filepath, 'w', encoding='utf-8') as file:
                    json.dump(data, file, ensure_ascii=False)
                print(f"Updated {filename}.")

if __name__ == "__main__":
    directory_path = "../www/data/youtube_details"
    update_json_files(directory_path)
