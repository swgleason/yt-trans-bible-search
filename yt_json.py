import os
import json
import uuid
import inspect

default_folder_path = "./www/data/youtube_details"

def process_json_files(folder_path, process_func, *args):
    results = []
    for filename in os.listdir(folder_path):
        if filename.endswith('.json'):
            file_path = os.path.join(folder_path, filename)
            try:
                with open(file_path, 'r') as file:
                    data = json.load(file)
                    if 'file_path' in inspect.signature(process_func).parameters:
                        result = process_func(data, file_path, *args)
                    else:
                        result = process_func(data, *args)
                    results.append(result)
            except json.JSONDecodeError:
                print(f"Error decoding JSON in file: {filename}")
    return results

def find_youtube_ids_without_verses(data):
    return [youtube_id for youtube_id, video_data in data.items() if not video_data['verses']]

def get_youtube_ids_without_verses(folder_path=default_folder_path):
    return [item for sublist in process_json_files(folder_path, find_youtube_ids_without_verses) for item in sublist]

def get_all_yt_keys(folder_path=default_folder_path):
    def process_func(data):
        return list(data.keys())  # Return keys from the current JSON file

    results = process_json_files(folder_path, process_func)

    # Flatten the list of lists into a single list
    all_keys = []
    for keys in results:
        all_keys.extend(keys)

    # Remove duplicate keys
    all_keys = list(set(all_keys))

    return all_keys

def count_youtube_ids(folder_path=default_folder_path):
    def count_func(data):
        return len(data)
    counts = process_json_files(folder_path, count_func)
    return sum(counts)

def count_empty_videos(folder_path=default_folder_path):
    def count_func(data):
        empty_videos = 0
        for video_data in data:
            if len(data[video_data]['excerpts']) == 0:
                empty_videos = empty_videos + 1
        return empty_videos
    counts = process_json_files(folder_path, count_func)
    return sum(counts)

def count_yt_channels(folder_path=default_folder_path):
    def count_func(data, channels):
        for video_data in data:
            channels.add(data[video_data]['producer'])
        return channels
    
    # Start with an empty set
    all_channels = set()
    
    # Process the JSON files and combine the sets
    set_array = process_json_files(folder_path, count_func, set())
    
    # Combine all sets into one
    for channels_set in set_array:
        all_channels |= channels_set  # Use the union operator to merge sets
    
    return len(all_channels)


def get_youtube_details(target_key, folder_path=default_folder_path):
    def get_details_func(data, target_key):
        if target_key in data:
            return data[target_key]
        return None
    results = process_json_files(folder_path, get_details_func, target_key)
    for result in results:
        if result is not None:
            return result
    return None

def find_or_create_json(folder_path=default_folder_path, size_limit=9*1024*1024):
    def find_file_func(data, file_path, size_limit):
        if os.path.getsize(file_path) < size_limit:
            return file_path
        return None
    
    existing_files = process_json_files(folder_path, find_file_func, size_limit)
    existing_files = [file for file in existing_files if file is not None]
    
    if existing_files:
        return existing_files[0]
    
    new_filename = f"youtube_details_{uuid.uuid4().hex}.json"
    new_file_path = os.path.join(folder_path, new_filename)
    
    with open(new_file_path, 'w') as f:
        json.dump({}, f)
    
    return new_file_path

def update_youtube_entry(youtube_id, new_data, folder_path=default_folder_path):
    def update_func(data, file_path, youtube_id, new_data):
        if youtube_id in data:
            data[youtube_id] = new_data
            with open(file_path, 'w') as file:
                json.dump(data, file)
            return True
        return False
    
    updated = process_json_files(folder_path, update_func, youtube_id, new_data)
    if any(updated):
        return True
    
    # If not found, add new entry
    file_path = find_or_create_json(folder_path)
    with open(file_path, 'r+') as file:
        data = json.load(file)
        data[youtube_id] = new_data
        file.seek(0)
        json.dump(data, file)
    
    return True

def calculate_average_verses_per_video(folder_path=default_folder_path):
    def count_verses_func(data):
        total_verses = 0
        videos_with_verses = 0
        
        for video_id, video_data in data.items():
            verse_count = len(video_data.get('verses', []))
            if verse_count > 0:
                total_verses += verse_count
                videos_with_verses += 1
        
        return {
            'total_verses': total_verses,
            'videos_with_verses': videos_with_verses
        }
    
    # Process all JSON files
    results = process_json_files(folder_path, count_verses_func)
    
    # Combine results
    total_verses = sum(result['total_verses'] for result in results)
    total_videos_with_verses = sum(result['videos_with_verses'] for result in results)
    
    # Calculate average
    if total_videos_with_verses == 0:
        return 0
    
    return total_verses / total_videos_with_verses
