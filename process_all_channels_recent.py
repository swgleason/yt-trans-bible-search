import subprocess
import sys

def process_recent_videos(channel_id):
    try:
        subprocess.run([sys.executable, 'process_youtube_channel_recent.py', channel_id])
    except subprocess.CalledProcessError as e:
        print(f"Error in process_youtube_channel_recent.py: {e}")

channel_queries = [
    {"channel_id": "UC3IbSWmA0f5f1Wc26xJhCIQ"}, # Ken Gurley
    {"channel_id": "UCyFpBqFAR4RkxWUZYkxehOg"} # Jeff Arnold
]

for item in channel_queries:
    channel_id = item["channel_id"]
    # Call the process_youtube_channel_recent.py script for each channel ID
    process_recent_videos(channel_id)
