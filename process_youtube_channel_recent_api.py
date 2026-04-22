from googleapiclient.discovery import build

import os
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.environ.get('YOUTUBE_API_KEY')
CHANNEL_ID = 'UCyFpBqFAR4RkxWUZYkxehOg'
NUMBER_OF_VIDEOS = 131

def get_most_recent_videos(api_key, channel_id, max_results=100):
    # Build the YouTube API client
    youtube = build('youtube', 'v3', developerKey=api_key)

    # Initialize variables
    videos = []
    next_page_token = None

    while len(videos) < max_results:
        # Step 1: Use the search method to retrieve the most recent videos
        search_response = youtube.search().list(
            channelId=channel_id,
            part='snippet',
            order='date',
            maxResults=min(50, max_results - len(videos)),  # Request only the needed number of videos
            type='video',
            pageToken=next_page_token
        ).execute()

        # Store the video IDs
        video_ids = [item['id']['videoId'] for item in search_response['items']]

        # Step 2: Retrieve video details using the videos method
        videos_response = youtube.videos().list(
            part='snippet,contentDetails,statistics',
            id=','.join(video_ids)
        ).execute()

        # Step 3: Extract video details
        for item in videos_response['items']:
            video_data = {
                'videoId': item['id'],
                'title': item['snippet']['title'],
                'description': item['snippet']['description'],
                'publishedAt': item['snippet']['publishedAt'],
                'thumbnail': item['snippet']['thumbnails']['high']['url'],
                'viewCount': item['statistics'].get('viewCount', 0),
                'likeCount': item['statistics'].get('likeCount', 0),
                'commentCount': item['statistics'].get('commentCount', 0),
                'duration': item['contentDetails']['duration'],
            }
            videos.append(video_data)

        # Check for the next page token
        next_page_token = search_response.get('nextPageToken')
        if not next_page_token:
            break

    return videos

if __name__ == "__main__":    
    # Get the most recent videos
    recent_videos = get_most_recent_videos(API_KEY, CHANNEL_ID, NUMBER_OF_VIDEOS)
    
    # Print the details of the videos
    for video in recent_videos:
        # print(f"Video ID: {video['videoId']}")
        # print(f"Title: {video['title']}")
        # print(f"Description: {video['description']}")
        # print(f"Published At: {video['publishedAt']}")
        # print(f"Thumbnail URL: {video['thumbnail']}")
        # print(f"View Count: {video['viewCount']}")
        # print(f"Like Count: {video['likeCount']}")
        # print(f"Comment Count: {video['commentCount']}")
        # print(f"Duration: {video['duration']}")
        # print("\n")
        print(f"https://www.youtube.com/watch?v={video['videoId']}")

    print(f"Total results found: {len(recent_videos)}")
