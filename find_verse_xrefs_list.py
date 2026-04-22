import pythonbible as bible
from pythonbible.errors import VersionMissingVerseError
from multi_bible_search import BibleSearch
import re
from collections import defaultdict
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
import os
import sys
sys.path.append(os.path.abspath('./bible-verse-search-app'))
from model import Evaluate
import json
import logging_module
from yt_json import get_youtube_details
from tqdm import tqdm

evaluator = Evaluate()
searcher = BibleSearch()
searcher.load_all()

# Define a data structure to represent scripture connections
class ScriptureConnection:
    def __init__(self, verse, xrefs=None, reciprocal=None, sources=None):
        self.verse = verse
        self.sources = sources if sources is not None else []
        self.xrefs = xrefs if xrefs is not None else []
        self.reciprocal = reciprocal if reciprocal is not None else []

    def __source_exists(self, id):
        for item in self.sources:
            if item.get("id") == id:
                return True
        return False
    
    def add_source(self, type, id):
        if not self.__source_exists(id):
            source = {
                "type": type,
                "id": id
            }
            self.sources.append(source)

    def add_xref(self, keywords, xrefs):
        # Search for the entry with the given keywords
        for entry in self.xrefs:
            if entry["keywords"] == keywords:
                # Use a set to store unique xrefs
                existing_xrefs = set(entry["xrefs"])
                for xref in xrefs:
                    existing_xrefs.add(xref)
                entry["xrefs"] = list(existing_xrefs)
                return
        
        # If the entry with the given keywords does not exist, create a new one with unique xrefs
        unique_xrefs = list(set(xrefs))
        self.xrefs.append({"keywords": keywords, "xrefs": unique_xrefs})
        
        # Add reciprocal connections, avoiding duplicates
        for xref in unique_xrefs:
            if xref in scripture_connections:
                scripture_connections[xref].add_reciprocal(keywords, self.verse)
            else:
                scripture_connections[xref] = ScriptureConnection(xref)
                scripture_connections[xref].add_reciprocal(keywords, self.verse)

    def add_reciprocal(self, keywords, xref):
        for entry in self.reciprocal:
            if entry["keywords"] == keywords and entry["xref"] == xref:
                return
        self.reciprocal.append({"keywords": keywords, "xref": xref})

    def to_dict(self):
        return {
            "verse": self.verse,
            "sources": self.sources,
            "xrefs": self.xrefs,
            "reciprocal": self.reciprocal
        }

    def __repr__(self):
        return f"{self.to_dict()}"

# Function to save data to JSON file
def save_to_json(data, filename):
    def convert_to_dict(item):
        if isinstance(item, dict):
            return item
        elif hasattr(item, 'to_dict'):
            return item.to_dict()
        else:
            return str(item)  # fallback for any other type

    with open(filename, 'w') as f:
        json.dump({verse: convert_to_dict(sc) for verse, sc in data.items()}, f)

# Function to compare string with number
def convert_string_to_int(string_value):
    try:
        return int(string_value)
    except ValueError:
        return 0

def is_whole_chapter(verse_range):
    try:
        parts = verse_range.split(':')
        if len(parts) < 2:
            return True  # Not a chapter:verse format, since no verse is present assuming whole chapter
        
        start_end_verses = parts[1].split('-')
        references = bible.get_references(parts[0])
        if not references:
            return False  # Invalid book reference, return true to skip
        
        num_verses = references[0].end_verse
        return (convert_string_to_int(start_end_verses[0]) == 1 and 
                (len(start_end_verses) == 1 or 
                 convert_string_to_int(start_end_verses[1]) >= convert_string_to_int(num_verses)))
    except Exception as e:
        print(f"Warning: Unexpected verse format '{verse_range}'. Treating as not whole chapter. Error: {e}")
        return False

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

# Function to convert NormalizedReference to string
def reference_to_string(reference):
    return bible.format_scripture_references([reference])

def split_verse(verse):
    # Tokenize the verse into sentences
    sentences = sent_tokenize(verse)
    
    # Further split sentences into words or sections as needed
    sections = []
    for sentence in sentences:
        # Split by commas and semicolons as well
        parts = re.split(r'[;?.!()]', sentence)
        sections.extend(parts)
    
    return sections

# Function to fetch the text of a verse from pythonbible
def fetch_verse_text(verse_id):
    try:
        return bible.get_verse_text(verse_id, version=bible.Version.KING_JAMES)
    except VersionMissingVerseError:
        print(f"Warning: Verse {verse_id} not found in KJV. Skipping.")
        return ""

def find_common_verses(result1, result2, threshold=0.50):
    # Convert result1 to a set
    references1 = set(result1)
    
    # Create a list of tuples (reference, similarity) from result2, filtered by threshold
    references2 = [(item['reference'], item['similarity']) for item in result2 if item['similarity'] > threshold]
    
    # Find common references and keep their similarities
    common_verses = [item for item in references2 if item[0] in references1]
    
    return [item[0] for item in common_verses]

# Function to find common phrases in a list of verse texts
def find_common_phrases(verse_texts):
    common_phrases = defaultdict(list)
    for verse1, text1 in verse_texts.items():
        # print(f"Verse: {text1}")
        chunks = split_verse(text1)
        for chunk in chunks:
            # print(f"Chunk: {chunk}")
            evaluator_verses = evaluator.get_verses(chunk, top=200)
            searcher_verses = searcher.search(chunk)
            common_verses = find_common_verses(searcher_verses, evaluator_verses)
            matching_references = [verse for verse in common_verses if verse in verse_texts]
            
            for match in matching_references:
                if match != verse1:
                    common_phrases[chunk].append((verse1, match))

    return common_phrases

# Function to load existing JSON data
def load_existing_data(filename):
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {filename} contains invalid JSON. Starting with empty data.")
    else:
        print(f"Info: {filename} does not exist. Starting with empty data.")
    return {}

def load_youtube_ids(filename):
    with open(filename, 'r') as f:
        data = json.load(f)
    
    # Use a set to automatically remove duplicates, then convert back to a list
    unique_ids = list(set(item['youtube_id'] for item in data))
    
    print(f"Loaded {len(unique_ids)} unique YouTube IDs out of {len(data)} total entries.")
    
    return unique_ids

def process_youtube_id(source_id):
    details = get_youtube_details(target_key=source_id)
    if not details or 'verses' not in details:
        print(f"Warning: No verse details found for YouTube ID {source_id}")
        return

    verses = details['verses']
    expanded_verses = []
    for verse in verses:
        try:
            if '-' in verse:
                if not is_whole_chapter(verse):
                    expanded_verses.extend(expand_verse_range(verse))
                else:
                    print(f"Skipping whole chapter: {verse}")
            else:
                expanded_verses.append(verse)
        except Exception as e:
            print(f"Error processing verse '{verse}' for YouTube ID {source_id}: {e}")
            continue

    # Convert expanded verses to string references
    expanded_verses_str = [reference_to_string(ref) if isinstance(ref, bible.NormalizedReference) else ref for ref in expanded_verses]

    verse_texts = {}
    for verse in expanded_verses_str:
        if verse not in scripture_connections:
            scripture_connections[verse] = ScriptureConnection(verse)
        
        references = bible.get_references(verse)
        verse_ids = bible.convert_references_to_verse_ids(references)
        verse_text = ' '.join(fetch_verse_text(verse_id) for verse_id in verse_ids)
        verse_texts[verse] = verse_text
        scripture_connections[verse].add_source("youtube", source_id)
    
    # Find common phrases in the verses
    common_phrases = find_common_phrases(verse_texts)

    # Create scripture connections based on common phrases
    for phrase, connections in common_phrases.items():
        for verse1, verse2 in connections:
            scripture_connections[verse1].add_xref(phrase, [verse2])

def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py <JSON_FILE>")
        sys.exit(1)

    json_file = sys.argv[1]
    youtube_ids = load_youtube_ids(json_file)

    global scripture_connections_file
    scripture_connections_file = 'scripture_connections.json'

    global existing_data
    existing_data = load_existing_data(scripture_connections_file)

    # If existing_data is empty, initialize it with an empty dictionary
    if not existing_data:
        save_to_json({}, scripture_connections_file)

    global scripture_connections
    scripture_connections = {}

    for verse in existing_data.keys():
        data = existing_data[verse]
        scripture_connections[verse] = ScriptureConnection(verse, 
                                                            xrefs=data.get('xrefs', []),
                                                            reciprocal=data.get('reciprocal', []),
                                                            sources=data.get('sources', []))

    # Process YouTube IDs with progress bar
    for source_id in tqdm(youtube_ids, desc="Processing YouTube IDs", unit="id"):
        process_youtube_id(source_id)

    # Convert to dictionary format
    result = {verse: sc.to_dict() for verse, sc in scripture_connections.items()}

    # Save to JSON file
    save_to_json(result, scripture_connections_file)

    print(f"\nScripture connections have been saved to {scripture_connections_file}")

if __name__ == "__main__":
    main()