import subprocess
import sys
import argparse

def read_file_to_array(file_path):
    lines = []
    with open(file_path, 'r') as file:
        for line in file:
            lines.append(line.strip())
    return lines

def process_video(video_url, force=False):
    try:
        command = [sys.executable, 'process_youtube_transcript.py', video_url]
        if force:
            command.append('--force')
        subprocess.run(command)
    except subprocess.CalledProcessError as e:
        print(f"Error process_youtube_transcript.py: {e}")

def main():
    parser = argparse.ArgumentParser(description='Process multiple YouTube videos from a file.')
    parser.add_argument('--file', default='youtube_urls.txt', help='Path to file containing YouTube URLs')
    parser.add_argument('--force', '-f', action='store_true', help='Force processing of videos even if they already exist')
    args = parser.parse_args()

    result = read_file_to_array(args.file)

    i = 0
    for url in result:
        i = i + 1
        fraction = i / len(result)
        percent = round(fraction * 100, 2)
        print()
        print("*****************************")
        print(f"* Processing video {i}, {percent}% complete: {url}")
        print("*****************************")
        print()
        process_video(url, args.force)

if __name__ == "__main__":
    main()