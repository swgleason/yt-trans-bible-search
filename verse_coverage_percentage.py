import os
from xref_json import process_json_files, count_verses, count_verses_with_sources, find_duplicate_verses, get_verses_with_most_sources, categorize_verses_by_source_count
from yt_json import count_yt_channels, calculate_average_verses_per_video

def count_unique_youtube_ids(folder_path):
    youtube_ids = set()

    def count_func(data):
        for video_id, video_data in data.items():
            youtube_ids.add(video_id)

    process_json_files(folder_path, count_func)
    return len(youtube_ids)

def count_empty_videos(folder_path):
    empty_count = 0

    def count_func(data):
        nonlocal empty_count
        for video_data in data.values():
            if 'excerpts' not in video_data or len(video_data['excerpts']) == 0:
                empty_count += 1

    process_json_files(folder_path, count_func)
    return empty_count

def count_disconnected_verses(folder_path):
    disconnected_count = 0

    def check_connections(data):
        nonlocal disconnected_count
        for verse_data in data.values():
            # Check if both xrefs and reciprocal arrays are empty
            if len(verse_data.get('xrefs', [])) == 0 and len(verse_data.get('reciprocal', [])) == 0:
                disconnected_count += 1

    process_json_files(folder_path, check_connections)
    return disconnected_count

# Main script
verse_data_folder = "./www/data/verse_details"
youtube_data_folder = "./www/data/youtube_details"

n = 5
top_verses = get_verses_with_most_sources(n)
category_counts = categorize_verses_by_source_count()

# Count various statistics
videos_cnt = count_unique_youtube_ids(youtube_data_folder)
channel_cnt = count_yt_channels(youtube_data_folder)
current_verses = count_verses(verse_data_folder)
videos_no_excerpts = count_empty_videos(youtube_data_folder)
total_verses = 31102
coverage = current_verses / total_verses
coverage_percentage = round(coverage * 100, 2)

disconnected_verses_count = count_disconnected_verses(verse_data_folder)

connected_cnt = current_verses - disconnected_verses_count
disconnected_fraction = disconnected_verses_count / total_verses
disconnected_percentage = round(disconnected_fraction * 100, 2)
updated_coverage = (current_verses - disconnected_verses_count) / total_verses
updated_coverage_percentage = round(updated_coverage * 100, 2)
new_verses_per_video = round(current_verses / videos_cnt, 2) if videos_cnt > 0 else 0
avg_verses_per_video = round(calculate_average_verses_per_video(), 2)
duplicate_verses = len(find_duplicate_verses())

print(f"Videos:\t\t\t{videos_cnt:,}")
print(f"Channels:\t\t{channel_cnt:,}")
print(f"KJV Verses:\t\t{total_verses:,}")
print(f"Identified Verses:\t{current_verses:,}")
print(f"Connected Verses:\t{connected_cnt:,}")
print(f"Disconnected Verses:\t{disconnected_verses_count:,}")
print(f"Identified %:\t\t{coverage_percentage}%")
print(f"Connected %:\t\t{updated_coverage_percentage}%")
print(f"Disconnected %:\t\t{disconnected_percentage}%")
print(f"Unique Verses/Video:\t{new_verses_per_video}")
print(f"Average Verses/Video:\t{avg_verses_per_video}")
print(f"Empty Videos:\t\t{videos_no_excerpts}")
print(f"Duplicate Verses:\t{duplicate_verses}")
print(f"Top {n} verses with the most sources:")
for verse, source_count in top_verses:
    print(f"{source_count}: {verse}")
print(f"Verse Categories by source:")
for category, count in category_counts.items():
    print(f"{count} verses: {category}")
