import os
from googleapiclient.discovery import build

# Set up the YouTube API client
api_key = 'AIzaSyD-sgvzQkdpxcjCZhdyujjpq_6Ip5jGRj0'
youtube = build('youtube', 'v3', developerKey=api_key)

# Array of playlist IDs
playlist_ids = [
    'PLEvPfP2885BSfz4WkZyT4NYBII6U4mj_D', # Paul Mooney
    'PL_MbVe3Bvlsrpws0vgMu3bhnXo-SvFJ6v', # Lee Stoneking
    'PLnShcQPj9uyqnoDEuyvziz8xRDsp5SHEI', # Billy Cole
    'PLQP_d_oxp4LHrDKLNYx2mGz_QJXmLk5fP', # Vesta Mangun
    'PLvM2cgYP6aR4t8ykGrUke5QlxUq7IX22F', # N.A. Urshan
    'PL4cmrHg60Qk_aLhfksq8FmWjosvSWZFdD' # David Shatwell
]

def get_playlist_name(playlist_id):
    playlist_response = youtube.playlists().list(
        part='snippet',
        id=playlist_id
    ).execute()
    return playlist_response['items'][0]['snippet']['title']

def get_playlist_videos(playlist_id):
    videos = []
    next_page_token = None

    while True:
        playlist_response = youtube.playlistItems().list(
            part='snippet',
            playlistId=playlist_id,
            maxResults=50,
            pageToken=next_page_token
        ).execute()

        for item in playlist_response['items']:
            video_id = item['snippet']['resourceId']['videoId']
            video_url = f'https://www.youtube.com/watch?v={video_id}'
            videos.append(video_url)

        next_page_token = playlist_response.get('nextPageToken')
        if not next_page_token:
            break

    return videos

def append_to_file(file_path, text):
    # Read the last line of the file
    with open(file_path, 'r') as file:
        lines = file.readlines()

    # Check if the last line is empty (or only contains whitespace)
    if not lines or lines[-1].strip():
        # If the last line is not empty or there are no lines, prepend a newline
        text = '\n' + text

    # Append the new text
    with open(file_path, 'a') as file:
        file.write(text)

for playlist_id in playlist_ids:
    playlist_name = get_playlist_name(playlist_id)
    video_urls = get_playlist_videos(playlist_id)
    
    print(f"\n--- {playlist_name} ---")
    for url in video_urls:
        print(url)
        append_to_file("youtube_urls.txt", url)
    print("-------------------")
