from googleapiclient.discovery import build

API_KEY = "AIzaSyD-sgvzQkdpxcjCZhdyujjpq_6Ip5jGRj0"

# List of search queries
channel_queries = [
    {"channel_id": "UCW7BMVPmyRsJ_IDuar3JsKA", "search_query": "David Reever"}
]

# Create a YouTube API client
youtube = build("youtube", "v3", developerKey=API_KEY)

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

def search_channel(channel_id, query, max_results=50, n=5, include_long_videos=False):
    results = []
    next_page_token = None
    mismatch_count = 0
    query_words = query.lower().split()

    while len(results) < max_results:
        params = {
            "part": "snippet",
            "channelId": channel_id,
            "q": query,
            "type": "video",
            "maxResults": min(50, max_results - len(results)),
            "pageToken": next_page_token
        }
        if include_long_videos:  # Assuming 'include_long_videos' is a boolean variable
            params["videoDuration"] = "long"
        request = youtube.search().list(**params)
        response = request.execute()
        new_items = response["items"]
        
        # Check if any query words are in the titles
        for item in new_items:
            title = item["snippet"]["title"].lower()
            if not any(word in title for word in query_words):
                mismatch_count += 1

        results.extend(new_items)

        # Break if mismatch count exceeds n
        if mismatch_count >= n:
            print(f"Breaking loop: {mismatch_count} results without query words.")
            break

        next_page_token = response.get("nextPageToken")

        if not next_page_token:
            break

    return results[:max_results]

def print_results(query, results):
    print(f"Results for '{query}':")
    for item in results:
        video_id = item["id"]["videoId"]
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        print(video_url)
        append_to_file("youtube_urls.txt", video_url)
    print("---\n")

# Loop through each channel query and search
for query_info in channel_queries:
    channel_id = query_info["channel_id"]
    search_query = query_info["search_query"]
    search_results = search_channel(channel_id, search_query, max_results=1000, include_long_videos=True)
    print_results(search_query, search_results)
    print(f"Total results found for '{search_query}': {len(search_results)}\n")
