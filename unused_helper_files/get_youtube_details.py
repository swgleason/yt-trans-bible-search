from pytube import YouTube

def read_file_to_array(file_path):
    lines = []
    with open(file_path, 'r') as file:
        for line in file:
            lines.append(line.strip())
    return lines

def get_youtube_video_details(url):
    yt = YouTube(url)
    
    title = yt.title
    channel_name = yt.author
    publish_date = yt.publish_date
    
    return title, channel_name, publish_date

file_path = 'youtube_urls.txt'
result = read_file_to_array(file_path)

query = "Stan Gleason"

query_words = query.lower().split()
print("Lower query:")
print(query_words)

i = 0
for url in result:
    i = i + 1
    title, channel_name, publish_date = get_youtube_video_details(url)
    print(f"Title: {title}, Channel: {channel_name}, Date: {publish_date}")
    lower_title = title.lower()
    print(f"Lower title: {lower_title}")
    if not any(word in lower_title for word in query_words):
        print(f"{query} not found")
    else:
        print("FOUND")

print(f"Total videos: {i}")
