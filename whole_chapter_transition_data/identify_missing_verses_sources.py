import os
import json

def analyze_saved_items(input_file):
    # Load the input data
    with open(input_file, 'r') as file:
        data = json.load(file)

    total_verses = 0
    saved_verses = 0
    total_sources = 0
    saved_sources = 0

    for item in data:
        verses_saved = item['verses_saved']
        sources_saved = item['sources_saved']

        total_verses += len(verses_saved)
        total_sources += len(sources_saved)

        for verse in verses_saved:
            if list(verse.values())[0]:
                saved_verses += 1

        for source in sources_saved:
            if list(source.values())[0]:
                saved_sources += 1

    print(f"{saved_verses} verses saved to youtube details out of {total_verses} total identified verses")
    print(f"{saved_sources} youtube sources saved to xrefs out of {total_sources} total identified sources")

    # Calculate and print percentages
    verse_percentage = (saved_verses / total_verses) * 100 if total_verses > 0 else 0
    source_percentage = (saved_sources / total_sources) * 100 if total_sources > 0 else 0

    print(f"Percentage of verses saved to youtube details: {verse_percentage:.2f}%")
    print(f"Percentage of sources saved to xrefs: {source_percentage:.2f}%")

def process_source_list(source_list_file, video_details_folder, verse_details_file):
    with open(source_list_file, 'r') as file:
        source_list = json.load(file)

    video_details = load_video_details(video_details_folder)
    verse_details = load_verse_details(verse_details_file)

    target_list = []

    for source_item in source_list:
        target_item = source_item.copy()
        youtube_id = source_item['youtube_id']
        verses = source_item['verses']

        verses_saved = []
        sources_saved = []

        # Check if verses are saved in video details
        video_detail = video_details.get(youtube_id, {})
        for verse in verses:
            verse_saved = verse in video_detail.get('verses', [])
            verses_saved.append({verse: verse_saved})

        # Check if sources are saved in verse details
        for verse in verses:
            verse_detail = verse_details.get(verse, {})
            source_saved = any(source['id'] == youtube_id for source in verse_detail.get('sources', []))
            sources_saved.append({verse: source_saved})

        target_item['verses_saved'] = verses_saved
        target_item['sources_saved'] = sources_saved
        target_list.append(target_item)

    return target_list

def load_video_details(folder):
    video_details = {}
    for filename in os.listdir(folder):
        if filename.endswith('.json'):
            with open(os.path.join(folder, filename), 'r') as file:
                data = json.load(file)
                video_details.update(data)
    return video_details

def load_verse_details(file_path):
    with open(file_path, 'r') as file:
        return json.load(file)

def filter_unsaved_items(data, output_file):
    # Filter the items
    filtered_data = []
    for item in data:
        if has_unsaved_verse_or_source(item):
            filtered_data.append(item)

    # Write the filtered data to the output file
    with open(output_file, 'w') as file:
        json.dump(filtered_data, file, indent=2)

    print(f"Excerpts containing missing verses or sources written to {output_file}")
    print(f"Total excerpt blocks: {len(data)}, Missing excerpt blocks: {len(filtered_data)}")

def is_multiple_verse_reference(verse_ref):
    # Check if the verse reference contains a dash
    return '-' in verse_ref

def has_unsaved_verse_or_source(item):
    # Check verses_saved
    for verse in item['verses_saved']:
        if not list(verse.values())[0]:
            return True
    
    # Check sources_saved
    for source in item['sources_saved']:
        source_ref = list(source.keys())[0]
        if not is_multiple_verse_reference(source_ref) and not list(source.values())[0]:
            return True
    
    return False

# Example usage
source_list_file = "replaced-whole-chapter-excerpts.json"
output_file = "missing_verses_sources.json"
video_details_folder = "../www/data/youtube_details"
verse_details_file = "scripture_connections_new_xref_script.json"

target_list = process_source_list(source_list_file, video_details_folder, verse_details_file)
filter_unsaved_items(target_list, output_file)
analyze_saved_items(output_file)
