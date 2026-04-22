import os
import sys
import json
import pythonbible as bible
from pythonbible.errors import VersionMissingVerseError
from multi_bible_search import BibleSearch
import re
from collections import defaultdict
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
sys.path.append(os.path.abspath('./bible-verse-search-app'))
from model import Evaluate
from yt_json import get_youtube_details

# Import functions from the verse data processor script
from xref_json import (
    process_json_files,
    get_verse_details,
    update_verse_entry,
    find_or_create_json
)

# Helper functions

def convert_string_to_int(string_value):
    try:
        return int(string_value)
    except ValueError:
        return 0

def is_whole_chapter(verse_range):
    parts = verse_range.split(':')
    start_end_verses = parts[1].split('-')
    references = bible.get_references(parts[0])
    num_verses = references[0].end_verse
    return convert_string_to_int(start_end_verses[0]) == 1 and convert_string_to_int(start_end_verses[1]) >= convert_string_to_int(num_verses)

def expand_verse_range(verse_range):
    if is_whole_chapter(verse_range):
        print(f"Skipping whole chapter: {verse_range}")
        return []
    
    references = bible.get_references(verse_range)
    verse_ids = bible.convert_references_to_verse_ids(references)
    expanded = []
    for verse_id in verse_ids:
        try:
            ref = bible.convert_verse_ids_to_references([verse_id])[0]
            expanded.append(ref)
        except VersionMissingVerseError:
            print(f"Warning: Verse ID {verse_id} not found in KJV. Skipping.")
    return expanded

def reference_to_string(reference):
    return bible.format_scripture_references([reference])

def split_verse(verse):
    sentences = sent_tokenize(verse)
    sections = []
    for sentence in sentences:
        parts = re.split(r'[;?.!()]', sentence)
        sections.extend(parts)
    return sections

def fetch_verse_text(verse_id):
    try:
        return bible.get_verse_text(verse_id, version=bible.Version.KING_JAMES)
    except VersionMissingVerseError:
        print(f"Warning: Verse {verse_id} not found in KJV. Skipping.")
        return ""

def find_common_verses(result1, result2, threshold=0.50):
    references1 = set(result1)
    references2 = [(item['reference'], item['similarity']) for item in result2 if item['similarity'] > threshold]
    common_verses = [item for item in references2 if item[0] in references1]
    return [item[0] for item in common_verses]

def find_common_phrases(verse_texts):
    common_phrases = defaultdict(list)
    for verse1, text1 in verse_texts.items():
        chunks = split_verse(text1)
        for chunk in chunks:
            evaluator_verses = evaluator.get_verses(chunk, top=200)
            searcher_verses = searcher.search(chunk)
            common_verses = find_common_verses(searcher_verses, evaluator_verses)
            matching_references = [verse for verse in common_verses if verse in verse_texts]
            
            for match in matching_references:
                if match != verse1:
                    common_phrases[chunk].append((verse1, match))
    return common_phrases

def check_variable(var):
    if var is None:
        return var
    elif isinstance(var, (list, dict, str, tuple, set)) and len(var) == 0:
        return None
    else:
        return var

# Main function
def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py <YOUTUBE_ID>")
        sys.exit(1)

    source_id = sys.argv[1]
    folder_path = "./www/data/verse_details"

    details = get_youtube_details(target_key=source_id)
    if not details:
        print(f"YouTube details not found for {source_id}")
        return

    verses = details['verses']

    global evaluator
    evaluator = Evaluate()
    global searcher
    searcher = BibleSearch()
    searcher.load_all()

    expanded_verses = []
    for verse in verses:
        if '-' in verse:
            if not is_whole_chapter(verse):
                expanded_verses.extend(expand_verse_range(verse))
            else:
                print(f"Skipping whole chapter: {verse}")
        else:
            expanded_verses.append(verse)

    expanded_verses_str = [reference_to_string(ref) if isinstance(ref, bible.NormalizedReference) else ref for ref in expanded_verses]

    verse_texts = {}
    for verse in expanded_verses_str:
        verse_data = get_verse_details(verse, folder_path)
        if not verse_data:
            verse_data = {
                "verse": verse,
                "sources": [],
                "xrefs": [],
                "reciprocal": []
            }
        
        if not any(source['id'] == source_id for source in verse_data['sources']):
            verse_data['sources'].append({"type": "youtube", "id": source_id})
        
        references = bible.get_references(verse)
        verse_ids = bible.convert_references_to_verse_ids(references)
        verse_text = ' '.join(fetch_verse_text(verse_id) for verse_id in verse_ids)
        verse_texts[verse] = verse_text
        
        update_verse_entry(verse, verse_data, folder_path)

    common_phrases = find_common_phrases(verse_texts)

    for phrase, connections in common_phrases.items():
        for verse1, verse2 in connections:
            verse1_data = get_verse_details(verse1, folder_path)
            if verse1_data:
                xref_entry = next((x for x in verse1_data['xrefs'] if x['keywords'] == phrase), None)
                if xref_entry:
                    if verse2 not in xref_entry['xrefs']:
                        xref_entry['xrefs'].append(verse2)
                else:
                    verse1_data['xrefs'].append({"keywords": phrase, "xrefs": [verse2]})
                update_verse_entry(verse1, verse1_data, folder_path)
            
            verse2_data = get_verse_details(verse2, folder_path)
            if verse2_data:
                reciprocal_entry = next((r for r in verse2_data['reciprocal'] if r['keywords'] == phrase and r['xref'] == verse1), None)
                if not reciprocal_entry:
                    verse2_data['reciprocal'].append({"keywords": phrase, "xref": verse1})
                update_verse_entry(verse2, verse2_data, folder_path)

    print(f"Scripture connections have been updated in {folder_path}")

if __name__ == "__main__":
    main()
