import pythonbible as bible
import re
import nltk
import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import defaultdict
from pythonbible.errors import VersionMissingVerseError
import sys

nltk.download('stopwords', quiet=True)
from nltk.corpus import stopwords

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

    def add_xref(self, keywords, xrefs, scripture_connections):
        for entry in self.xrefs:
            if entry["keywords"] == keywords:
                entry["xrefs"].extend(xrefs)
                return
        self.xrefs.append({"keywords": keywords, "xrefs": xrefs})
        for xref in xrefs:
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

# Function to fetch the text of a verse from pythonbible
def fetch_verse_text(verse_id):
    try:
        return bible.get_verse_text(verse_id, version=bible.Version.KING_JAMES)
    except VersionMissingVerseError:
        print(f"Warning: Verse {verse_id} not found in KJV. Skipping.")
        return ""

# Function to process the text and remove common words
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'\b\w{1,2}\b', '', text)  # remove short words (1-2 characters)
    words = re.findall(r'\b\w+\b', text)
    stop_words = set(stopwords.words('english'))
    filtered_words = [word for word in words if word not in stop_words]
    return ' '.join(filtered_words) if filtered_words else text  # Return original text if no words left after filtering

# Function to find significant phrases in a list of verse texts using TF-IDF
def find_significant_phrases(verse_texts):
    # Filter out empty texts
    non_empty_texts = {k: v for k, v in verse_texts.items() if v.strip()}
    
    if not non_empty_texts:
        return {}

    vectorizer = TfidfVectorizer(min_df=1)  # Allow terms that appear in only one document
    tfidf_matrix = vectorizer.fit_transform(non_empty_texts.values())
    feature_names = vectorizer.get_feature_names_out()
    dense_matrix = tfidf_matrix.todense()

    significant_phrases = defaultdict(list)
    for verse, text in non_empty_texts.items():
        index = list(non_empty_texts.keys()).index(verse)
        tfidf_scores = dense_matrix[index].tolist()[0]
        sorted_items = sorted([(score, feature_names[i]) for i, score in enumerate(tfidf_scores)], reverse=True)
        significant_words = [item[1] for item in sorted_items if item[0] > 0]
        for word in significant_words[:5]:  # use top 5 significant words
            for other_verse, other_text in non_empty_texts.items():
                if verse != other_verse and word in other_text:
                    significant_phrases[word].append((verse, other_verse))
    return significant_phrases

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

# Function to expand a verse range into individual verses
def expand_verse_range(verse_range):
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

# Main function
def main():
    scripture_connections_file = 'scripture_connections.json'
    source_details = 'youtube_details.json'

    if len(sys.argv) < 2:
        print("Usage: python script.py <YOUTUBE_ID>")
        sys.exit(1)

    source_id = sys.argv[1]

    youtube_details_data = load_existing_data(source_details)
    
   # Load existing data
    existing_data = load_existing_data(scripture_connections_file)

    # If existing_data is empty, initialize it with an empty dictionary
    if not existing_data:
        save_to_json({}, scripture_connections_file) 

    # List of verses
    verses = youtube_details_data[source_id]['verses']

    # Expand ranges into individual verses
    expanded_verses = []
    for verse in verses:
        if '-' in verse:
            expanded_verses.extend(expand_verse_range(verse))
        else:
            expanded_verses.append(verse)

    # Convert expanded verses to string references
    expanded_verses_str = [reference_to_string(ref) if isinstance(ref, bible.NormalizedReference) else ref for ref in expanded_verses]

    # Add new verses that are not in existing data
    all_verses = list(set(expanded_verses_str) | set(existing_data.keys()))

    # Fetch the text of each verse and map it to its ID
    verse_texts = {}
    scripture_connections = {}
    for verse in all_verses:
        if verse in existing_data:
            data = existing_data[verse]
            scripture_connections[verse] = ScriptureConnection(verse, 
                                                               xrefs=data.get('xrefs', []),
                                                               reciprocal=data.get('reciprocal', []),
                                                               sources=data.get('sources', []))
            verse_texts[verse] = preprocess_text(data.get('text', ''))
        else:
            scripture_connections[verse] = ScriptureConnection(verse)
            references = bible.get_references(verse)
            verse_ids = bible.convert_references_to_verse_ids(references)
            verse_text = ' '.join(fetch_verse_text(verse_id) for verse_id in verse_ids)
            verse_texts[verse] = preprocess_text(verse_text)
        
        # Add source to all verses
        scripture_connections[verse].add_source("youtube", source_id)

    # Find significant phrases in the verses
    significant_phrases = find_significant_phrases(verse_texts)

    # Create scripture connections based on significant phrases
    for phrase, connections in significant_phrases.items():
        for verse1, verse2 in connections:
            scripture_connections[verse1].add_xref(phrase, [verse2], scripture_connections)

    # Convert to dictionary format and include the verse text
    result = {verse: {**sc.to_dict(), 'text': verse_texts[verse]} for verse, sc in scripture_connections.items()}

    # Save to JSON file
    save_to_json(result, scripture_connections_file)

    print(f"Scripture connections have been saved to {scripture_connections_file}")  # Updated reference

if __name__ == "__main__":
    main()
