import json
import os
from pathlib import Path
from typing import Dict, Set

def load_json_file(file_path: Path) -> dict:
    """Load and parse a JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error loading {file_path}: {e}")
        return {}  # Return an empty dict if there's an error

def save_json_file(file_path: Path, data: dict):
    """Save data to a JSON file with pretty printing."""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f)

def process_youtube_files(youtube_folder: Path) -> Dict[str, Set[str]]:
    """
    Process all YouTube JSON files to create a mapping of verse references to YouTube IDs.
    Returns: Dict[verse_reference, Set[youtube_ids]]
    """
    verse_to_videos = {}
    
    for file_path in youtube_folder.glob('*.json'):
        youtube_data = load_json_file(file_path)
        
        # Process each YouTube video entry
        for youtube_id, video_details in youtube_data.items():
            if 'verses' in video_details:
                # Add this YouTube ID to each verse's set of sources
                for verse in video_details['verses']:
                    # Skip verses that contain a dash (e.g., Proverbs 1:1-2)
                    if '-' in verse:
                        continue
                    if verse not in verse_to_videos:
                        verse_to_videos[verse] = set()
                    verse_to_videos[verse].add(youtube_id)
    
    return verse_to_videos

def update_verse_files(verse_folder: Path, verse_to_videos: Dict[str, Set[str]]) -> tuple[int, int]:
    """
    Update verse JSON files with any missing YouTube sources.
    Returns: (number_of_files_updated, total_sources_added)
    """
    files_updated = 0
    sources_added = 0
    
    for file_path in verse_folder.glob('*.json'):
        file_modified = False
        verse_data = load_json_file(file_path)
        
        # Process each verse entry in the file
        for verse_ref, verse_details in verse_data.items():
            if verse_ref in verse_to_videos:
                # Get existing YouTube sources
                existing_sources = {
                    source['id'] 
                    for source in verse_details.get('sources', [])
                    if source['type'] == 'youtube'
                }
                
                # Find missing YouTube sources
                missing_sources = verse_to_videos[verse_ref] - existing_sources
                
                if missing_sources:
                    # Initialize sources array if it doesn't exist
                    if 'sources' not in verse_details:
                        verse_details['sources'] = []
                    
                    # Add missing sources
                    for youtube_id in missing_sources:
                        verse_details['sources'].append({
                            'type': 'youtube',
                            'id': youtube_id
                        })
                    file_modified = True
                    sources_added += len(missing_sources)
        
        # Save the file if modifications were made
        if file_modified:
            save_json_file(file_path, verse_data)
            files_updated += 1
    
    return files_updated, sources_added

def main():
    # Configure these paths according to your folder structure
    youtube_folder = Path('./www/data/youtube_details')
    verse_folder = Path('./www/data/verse_details')
    
    # Ensure folders exist
    if not youtube_folder.exists() or not verse_folder.exists():
        raise FileNotFoundError("One or both input folders do not exist")
    
    print("Processing YouTube files...")
    verse_to_videos = process_youtube_files(youtube_folder)
    
    print(f"Found {len(verse_to_videos)} unique verse references in YouTube data")
    
    print("\nUpdating verse files...")
    files_updated, sources_added = update_verse_files(verse_folder, verse_to_videos)
    
    print(f"\nSummary:")
    print(f"Files updated: {files_updated}")
    print(f"New sources added: {sources_added}")

if __name__ == '__main__':
    main()
