# process_youtube_transcript.py
import sys
import subprocess
import re
import json
import os
import logging_module
import argparse
from yt_json import get_youtube_details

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

def find_bible_excerpts(video_id):
    try:
        subprocess.run([sys.executable, 'analyze_youtube_transcript.py', video_id])
    except subprocess.CalledProcessError as e:
        print(f"Error analyze_youtube_transcript.py: {e}")

def find_verse_xrefs(video_id):
    try:
        subprocess.run([sys.executable, 'find_verse_xrefs.py', video_id])
    except subprocess.CalledProcessError as e:
        print(f"Error find_verse_xrefs.py: {e}")

def main():
    parser = argparse.ArgumentParser(description='Process YouTube videos for Bible excerpts and verse cross-references.')
    parser.add_argument('url', help='YouTube URL to process')
    parser.add_argument('--force', '-f', action='store_true', help='Reprocess verse cross-references even if video exists')
    args = parser.parse_args()

    video_url = args.url

    pattern_v = r'(?:v=)([a-zA-Z0-9_-]{11})'
    pattern_url = r'(?:youtube\.com\/(?:watch\?v=|live\/|embed\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})'
    
    match_v = re.search(pattern_v, video_url)
    match_url = re.search(pattern_url, video_url)
    
    if match_v:
        video_id = match_v.group(1)
    elif match_url:
        video_id = match_url.group(1)
    else:
        print(f"Could not find the YouTube id from the url: {video_url}")
        return

    youtube_details = get_youtube_details(target_key=video_id)
    
    if not youtube_details:
        # For new videos, run both processes
        find_bible_excerpts(video_id)
        find_verse_xrefs(video_id)
    elif args.force:
        # For existing videos with force flag, only rerun verse cross-references
        print(f"Force flag used - reprocessing verse cross-references for video {video_id}")
        find_bible_excerpts(video_id)
        find_verse_xrefs(video_id)
    else:
        print(f"Video {video_id} already exists. Skipping. Use --force to reprocess verse cross-references.")

if __name__ == "__main__":
    main()