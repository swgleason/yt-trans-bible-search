import requests
import re
import urllib.parse
import time
import subprocess
import sys
import os
import json

def process_video(video_url):
    try:
        subprocess.run([sys.executable, 'process_youtube_transcript.py', video_url])
    except subprocess.CalledProcessError as e:
        print(f"Error process_youtube_transcript.py: {e}")

# Function to load existing JSON data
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

def get_youtube_ids(source_details):
    youtube_details_data = load_existing_data(source_details)
    return youtube_details_data.keys()

video_ids = get_youtube_ids("youtube_details.json")
print(video_ids)

video_count = len(video_ids)
print(f"\nTotal unique videos found: {video_count}")

i = 0
for video_id in video_ids:
    i = i + 1
    print(f"Prosessing video {i}: https://www.youtube.com/watch?v={video_id}")
    process_video(f"https://www.youtube.com/watch?v={video_id}")
