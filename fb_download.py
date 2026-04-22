import requests
import yt_dlp  # install using `pip install yt-dlp`

# Replace with your own Facebook Page ID and Access Token
PAGE_ID = "your_facebook_page_id"
ACCESS_TOKEN = "your_access_token"

def get_facebook_videos(page_id, access_token):
    """
    Gets a list of video URLs from the Facebook page.
    """
    video_urls = []
    url = f"https://graph.facebook.com/v14.0/{page_id}/videos"
    params = {
        'access_token': access_token,
        'fields': 'source',  # `source` contains the direct URL for video
        'limit': 100  # Limit can be adjusted as needed
    }

    while url:
        response = requests.get(url, params=params)
        data = response.json()
        
        if 'data' in data:
            for video in data['data']:
                video_urls.append(video['source'])

        # Check for next page of results
        url = data.get('paging', {}).get('next')

    return video_urls

def download_videos(video_urls):
    """
    Downloads videos using yt-dlp from a list of URLs.
    """
    ydl_opts = {
        'format': 'best',  # Get the highest quality video
        'outtmpl': '%(title)s.%(ext)s',  # Name files based on title
        'quiet': True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for video_url in video_urls:
            try:
                print(f"Downloading: {video_url}")
                ydl.download([video_url])
            except Exception as e:
                print(f"Error downloading {video_url}: {e}")

# Run the script
video_urls = get_facebook_videos(PAGE_ID, ACCESS_TOKEN)
if video_urls:
    download_videos(video_urls)
else:
    print("No videos found or unable to fetch video URLs.")
