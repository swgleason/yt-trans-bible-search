from pytube import YouTube

url = f'https://www.youtube.com/watch?v=oFyhsbPo7kA'
yt = YouTube(url)

print(yt.publish_date)