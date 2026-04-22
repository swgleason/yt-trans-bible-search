import os
import json
import uuid
import inspect
import platform
import time

default_folder_path = "./www/data/verse_details"

if platform.system() == 'Windows':
    import msvcrt
    def try_lock_file(file):
        try:
            msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except (IOError, PermissionError):
            return False
            
    def unlock_file(file):
        try:
            msvcrt.locking(file.fileno(), msvcrt.LK_UNLCK, 1)
        except (IOError, PermissionError):
            pass
else:
    import fcntl
    def try_lock_file(file):
        try:
            fcntl.flock(file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except (IOError, PermissionError):
            return False
            
    def unlock_file(file):
        try:
            fcntl.flock(file.fileno(), fcntl.LOCK_UN)
        except (IOError, PermissionError):
            pass

def safe_write_json(file_path, data, max_retries=3, retry_delay=0.1):
    """
    Safely writes JSON data to a file using file locking.
    
    Args:
        file_path (str): Path to the JSON file
        data (dict): Data to write
        max_retries (int): Maximum number of retry attempts
        retry_delay (float): Delay between retries in seconds
        
    Returns:
        bool: True if write was successful, False otherwise
    """
    for attempt in range(max_retries):
        try:
            with open(file_path, 'r+') as file:
                if not try_lock_file(file):
                    if attempt == max_retries - 1:
                        return False
                    time.sleep(retry_delay)
                    continue
                
                try:
                    file.seek(0)
                    json.dump(data, file)
                    file.truncate()
                    return True
                finally:
                    unlock_file(file)
        except (IOError, PermissionError):
            if attempt == max_retries - 1:
                return False
            time.sleep(retry_delay)
    
    return False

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

def find_missing_youtube_keys(youtube_ids, folder_path=default_folder_path):
    def process_func(data):
        sources = []
        for verse_data in data.values():
            sources.extend([source['id'] for source in verse_data['sources']])
        return sources

    all_sources = process_json_files(folder_path, process_func)
    all_sources = set(sum(all_sources, []))
    return list(set(youtube_ids) - all_sources)

def check_youtube_source_exists(verse, youtube_id, folder_path=default_folder_path):
    """
    Checks if a specified YouTube source ID is associated with a given verse in the JSON files.
    
    Args:
        verse (str): The verse reference to check (e.g., "Genesis 1:1").
        youtube_id (str): The YouTube video ID to look for.
        folder_path (str): Path to the folder containing verse JSON files.
        
    Returns:
        bool: True if the YouTube source exists for the verse, False otherwise.
    """
    def check_func(data, verse, youtube_id):
        # Check if the verse exists and has sources with the given YouTube ID
        if verse in data:
            for source in data[verse].get('sources', []):
                if source['type'] == 'youtube' and source['id'] == youtube_id:
                    return True
        return False
    
    # Process all JSON files to check for the YouTube source in the specified verse
    results = process_json_files(folder_path, check_func, verse, youtube_id)
    
    # Return True if any of the results found the YouTube source, False otherwise
    return any(results)

def count_verses(folder_path=default_folder_path):
    def count_func(data):
        return len(data)
    counts = process_json_files(folder_path, count_func)
    return sum(counts)

def count_verses_with_sources(folder_path=default_folder_path):
    def count_func(data):
        verses_with_sources = sum(1 for verse_data in data.values() if verse_data['sources'])
        return verses_with_sources
    counts = process_json_files(folder_path, count_func)
    return sum(counts)

def count_unique_youtube_ids(folder_path=default_folder_path):
    def count_func(data, youtube_ids):
        for verse_data in data.values():
            for source in verse_data['sources']:
                if source['type'] == 'youtube':
                    youtube_ids.add(source['id'])
        return youtube_ids
    
    all_youtube_ids = set()
    id_sets = process_json_files(folder_path, count_func, set())
    
    for id_set in id_sets:
        all_youtube_ids |= id_set
    
    return len(all_youtube_ids)

def get_verse_details(target_verse, folder_path=default_folder_path):
    def get_details_func(data, target_verse):
        if target_verse in data:
            return data[target_verse]
        return None
    results = process_json_files(folder_path, get_details_func, target_verse)
    for result in results:
        if result is not None:
            return result
    return None

def find_or_create_json(folder_path=default_folder_path, size_limit=5*1024*1024):
    def find_file_func(data, file_path, size_limit):
        if os.path.getsize(file_path) < size_limit:
            return file_path
        return None
    
    existing_files = process_json_files(folder_path, find_file_func, size_limit)
    existing_files = [file for file in existing_files if file is not None]
    
    if existing_files:
        return existing_files[0]
    
    new_filename = f"verse_details_{uuid.uuid4().hex}.json"
    new_file_path = os.path.join(folder_path, new_filename)
    
    try:
        with open(new_file_path, 'w') as f:
            if try_lock_file(f):
                json.dump({}, f)
                unlock_file(f)
                return new_file_path
            return None
    except (IOError, PermissionError):
        return None

def update_verse_entry(verse, new_data, folder_path=default_folder_path):
    def update_func(data, file_path, verse, new_data):
        if verse in data:
            data[verse] = new_data
            return safe_write_json(file_path, data)
        return False
    
    updated = process_json_files(folder_path, update_func, verse, new_data)
    if any(updated):
        return True
    
    # If not found, add new entry
    file_path = find_or_create_json(folder_path)
    try:
        with open(file_path, 'r') as file:
            data = json.load(file)
        data[verse] = new_data
        return safe_write_json(file_path, data)
    except (IOError, json.JSONDecodeError):
        return False
    
def find_duplicate_verses(folder_path=default_folder_path):
    """
    Searches through all JSON files in the specified folder and returns a list of verse keys
    that appear in multiple files.
    
    Args:
        folder_path (str): Path to the folder containing JSON files. Defaults to default_folder_path.
        
    Returns:
        dict: A dictionary where keys are duplicate verse IDs and values are lists of file paths
              where they appear.
    """
    def collect_verses_func(data, file_path):
        # Return a tuple of verse keys and the file path
        return (set(data.keys()), file_path)
    
    # Collect verses from all files with their corresponding file paths
    results = process_json_files(folder_path, collect_verses_func)
    
    # Create a dictionary to track which files each verse appears in
    verse_locations = {}
    
    # Process results to find duplicates
    for verse_set, file_path in results:
        for verse in verse_set:
            if verse not in verse_locations:
                verse_locations[verse] = []
            verse_locations[verse].append(file_path)
    
    # Filter to only verses that appear in multiple files
    duplicates = {
        verse: locations 
        for verse, locations in verse_locations.items() 
        if len(locations) > 1
    }
    
    return duplicates

def merge_verse_entries(verse_key, folder_path=default_folder_path):
    """
    Finds all instances of a verse across files and merges them into a single entry,
    ensuring unique keywords in xrefs.
    
    Args:
        verse_key (str): The verse reference to merge (e.g., "Matthew 13:2")
        folder_path (str): Path to the folder containing JSON files
        
    Returns:
        tuple: (merged_data, file_paths) where merged_data is the combined verse entry
               and file_paths is a list of files where the verse was found
    """
    def collect_verse_data(data, file_path, target_verse):
        if target_verse in data:
            return (data[target_verse], file_path)
        return None
    
    # Collect all instances of the verse
    results = process_json_files(folder_path, collect_verse_data, verse_key)
    results = [r for r in results if r is not None]
    
    if not results:
        return None, []
    
    file_paths = [file_path for _, file_path in results]
    verse_entries = [entry for entry, _ in results]
    
    # Start with the first entry as our base
    merged = verse_entries[0].copy()
    
    def merge_sources(existing_list, new_list):
        """Merge sources while avoiding duplicates"""
        existing_keys = {f"{item['type']}:{item['id']}" for item in existing_list}
        unique_new = [item for item in new_list 
                     if f"{item['type']}:{item['id']}" not in existing_keys]
        return existing_list + unique_new
    
    def merge_xrefs(existing_list, new_list):
        """Merge xrefs while combining references for duplicate keywords"""
        keyword_map = {}
        
        # Process existing xrefs
        for item in existing_list:
            keyword = item['keywords'].strip()
            if keyword not in keyword_map:
                keyword_map[keyword] = set(item['xrefs'])
            else:
                keyword_map[keyword].update(item['xrefs'])
        
        # Process new xrefs
        for item in new_list:
            keyword = item['keywords'].strip()
            if keyword not in keyword_map:
                keyword_map[keyword] = set(item['xrefs'])
            else:
                keyword_map[keyword].update(item['xrefs'])
        
        # Convert back to list format
        return [
            {'keywords': keyword, 'xrefs': sorted(list(xrefs))}
            for keyword, xrefs in keyword_map.items()
        ]
    
    def merge_reciprocal(existing_list, new_list):
        """Merge reciprocal references while avoiding duplicates"""
        existing_keys = {f"{item['keywords']}:{item['xref']}" for item in existing_list}
        unique_new = [item for item in new_list 
                     if f"{item['keywords']}:{item['xref']}" not in existing_keys]
        return existing_list + unique_new
    
    # Merge the remaining entries
    for entry in verse_entries[1:]:
        # Merge sources
        merged['sources'] = merge_sources(
            merged.get('sources', []),
            entry.get('sources', [])
        )
        
        # Merge xrefs with unique keywords
        merged['xrefs'] = merge_xrefs(
            merged.get('xrefs', []),
            entry.get('xrefs', [])
        )
        
        # Merge reciprocal references
        merged['reciprocal'] = merge_reciprocal(
            merged.get('reciprocal', []),
            entry.get('reciprocal', [])
        )
    
    return merged, file_paths

def consolidate_verse_entry(verse_key, folder_path=default_folder_path):
    merged_data, file_paths = merge_verse_entries(verse_key, folder_path)
    
    if not merged_data:
        return False
    
    # Delete the verse from all original files
    for file_path in file_paths:
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            if verse_key in data:
                del data[verse_key]
                if not safe_write_json(file_path, data):
                    return False
        except (IOError, json.JSONDecodeError):
            return False
    
    # Add the merged verse to a single file
    return update_verse_entry(verse_key, merged_data, folder_path)

def get_verses_with_most_sources(n: int = 10, folder_path: str = default_folder_path) -> list:
    """
    Returns the top N verses that have the most sources across all JSON files.
    
    Args:
        n (int): Number of top verses to return
        folder_path (str): Path to the folder containing verse JSON files
        
    Returns:
        list: List of tuples (verse_ref, source_count) sorted by source count in descending order
    """
    def count_sources_func(data):
        verse_counts = {}
        for verse_ref, verse_details in data.items():
            source_count = len(verse_details.get('sources', []))
            verse_counts[verse_ref] = source_count
        return verse_counts

    # Process all JSON files and collect verse counts
    all_results = process_json_files(folder_path, count_sources_func)
    
    # Combine results from all files
    combined_counts = {}
    for result in all_results:
        for verse_ref, count in result.items():
            if verse_ref not in combined_counts or count > combined_counts[verse_ref]:
                combined_counts[verse_ref] = count
    
    # Sort by count and get top N
    sorted_verses = sorted(
        combined_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )[:n]
    
    # Return list of (verse, count) tuples
    return [(verse, count) for verse, count in sorted_verses]

def categorize_verses_by_source_count(folder_path: str = default_folder_path) -> dict:
    """
    Categorizes verses based on their number of sources into specific range categories.
    
    Args:
        folder_path (str): Path to the folder containing verse JSON files
        
    Returns:
        dict: Dictionary with categories as keys and counts of verses in each category as values
    """
    def count_sources_func(data):
        verse_counts = {}
        for verse_ref, verse_details in data.items():
            source_count = len(verse_details.get('sources', []))
            verse_counts[verse_ref] = source_count
        return verse_counts
    
    # Process all JSON files and collect verse counts
    all_results = process_json_files(folder_path, count_sources_func)
    
    # Combine results from all files
    combined_counts = {}
    for result in all_results:
        for verse_ref, count in result.items():
            if verse_ref not in combined_counts or count > combined_counts[verse_ref]:
                combined_counts[verse_ref] = count
    
    # Initialize categories
    categories = {
        "≥80 sources": 0,
        "60-79 sources": 0,
        "40-59 sources": 0,
        "21-39 sources": 0,
        "2-20 sources": 0,
        "1 sources": 0
    }
    
    # Categorize verses
    for verse_ref, count in combined_counts.items():
        if count >= 80:
            categories["≥80 sources"] += 1
        elif count >= 60:
            categories["60-79 sources"] += 1
        elif count >= 40:
            categories["40-59 sources"] += 1
        elif count >= 21:
            categories["21-39 sources"] += 1
        elif count >= 2:
            categories["2-20 sources"] += 1
        else:
            categories["1 sources"] += 1
    
    return categories

def add_youtube_source_to_verse(verse: str, youtube_id: str, folder_path: str = default_folder_path) -> bool:
    """
    Adds a YouTube source ID to a verse's sources if the verse exists and the source isn't already present.
    
    Args:
        verse (str): The verse reference to update (e.g., "Genesis 1:1")
        youtube_id (str): The YouTube video ID to add
        folder_path (str): Path to the folder containing verse JSON files
        
    Returns:
        bool: True if source was added successfully, False if verse not found or source already exists
    """
    # Get the existing verse data
    verse_data = get_verse_details(verse, folder_path)
    if not verse_data:
        return False
    
    # Check if source already exists
    existing_sources = verse_data.get('sources', [])
    for source in existing_sources:
        if source['type'] == 'youtube' and source['id'] == youtube_id:
            return False  # Source already exists
    
    # Add new source
    new_source = {'type': 'youtube', 'id': youtube_id}
    verse_data['sources'] = existing_sources + [new_source]
    
    # Update the verse entry
    return update_verse_entry(verse, verse_data, folder_path)
