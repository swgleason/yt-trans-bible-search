import feedparser
import subprocess
import sys

def process_video(video_url):
    try:
        subprocess.run([sys.executable, 'process_youtube_transcript.py', video_url])
    except subprocess.CalledProcessError as e:
        print(f"Error processing {video_url}: {e}")

def get_recent_videos(channel_id, max_results):
    # Construct the RSS feed URL
    rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    
    # Parse the RSS feed
    feed = feedparser.parse(rss_url)
    
    videos = []
    for entry in feed.entries[:max_results]:
        video_data = {
            'title': entry.title,
            'video_url': entry.link,
            'published': entry.published
        }
        videos.append(video_data)
    
    return videos

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python script.py <CHANNEL_ID>")
        sys.exit(1)

    CHANNEL_ID = sys.argv[1]
    MAX_RESULTS = 15

    recent_videos = get_recent_videos(CHANNEL_ID, MAX_RESULTS)
    for i, video in enumerate(recent_videos, 1):
        print(f"Processing video {i}: {video['video_url']}")
        process_video(video['video_url'])
        print()
