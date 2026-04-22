import requests
import re
import urllib.parse
import time
import subprocess
import sys
import argparse
import logging_module

def process_video(video_url):
    try:
        subprocess.run([sys.executable, 'process_youtube_transcript.py', video_url])
    except subprocess.CalledProcessError as e:
        print(f"Error process_youtube_transcript.py: {e}")

def search_youtube_channel(channel_id, search_query, max_pages=5):
    base_url = "https://www.youtube.com/channel/"
    initial_search_url = f"{base_url}{channel_id}/search?query={urllib.parse.quote(search_query)}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    video_ids = []
    continuation_token = None
    page_count = 0

    while page_count < max_pages:
        if continuation_token:
            data = {
                "continuation": continuation_token,
                "context": {
                    "client": {
                        "clientName": "WEB",
                        "clientVersion": "2.20210721.00.00"
                    }
                }
            }
            response = requests.post("https://www.youtube.com/youtubei/v1/search?key=" + os.environ.get('YOUTUBE_INNERTUBE_KEY'), json=data, headers=headers)
        else:
            response = requests.get(initial_search_url, headers=headers)

        if response.status_code == 200:
            page_count += 1
            content = response.text
            
            new_video_ids = re.findall(r'"videoId":"([^"]+)"', content)
            video_ids.extend(new_video_ids)
            
            print(f"Page {page_count}: Found {len(new_video_ids)} new videos. Total: {len(video_ids)}")
            
            continuation_match = re.search(r'"continuationCommand":{"token":"([^"]+)"', content)
            if continuation_match:
                continuation_token = continuation_match.group(1)
                print(f"Found continuation token: {continuation_token[:20]}...")
            else:
                print("No continuation token found. Ending search.")
                break
            
            time.sleep(2)  # Add a delay to avoid rate limiting
        else:
            print(f"Error: Unable to fetch search results. Status code: {response.status_code}")
            break

    return list(set(video_ids))  # Remove duplicates

# Example usage
parser = argparse.ArgumentParser(description="Search videos on a YouTube channel")
parser.add_argument("channel_id", help="The ID of the YouTube channel")
parser.add_argument("search_query", help="The search criteria")

args = parser.parse_args()

channel_id = args.channel_id
search_query = args.search_query

video_ids = search_youtube_channel(channel_id, search_query, max_pages=25)

video_count = len(video_ids)
print(f"\nTotal unique videos found: {video_count} for {search_query}")

i = 0
for video_id in video_ids:
    i = i + 1
    print()
    print("*****************************")
    print(f"Prosessing video {i}: https://www.youtube.com/watch?v={video_id}")
    print()
    process_video(f"https://www.youtube.com/watch?v={video_id}")
