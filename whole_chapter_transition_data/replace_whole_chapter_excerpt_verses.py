import re
import json
import sys
import os
sys.path.append(os.path.abspath('./bible_verse_search_app'))
from model import Evaluate

def extract_book_name(reference):
    """Extract the book name from a Bible reference."""
    book_names = get_book_names()
    reference = re.sub(r'^[1-3]\s+', '', reference.lower())
    
    for book in book_names:
        if reference.startswith(book):
            return book.title()

    # If no match found, try to match partial book names
    for book in book_names:
        if book in reference:
            return book.title()

    print(f"Warning: Could not extract book name from '{reference}'")
    return None

def get_book_names():
    """List of book names."""
    return [
        "genesis", "exodus", "leviticus", "numbers", "deuteronomy", "joshua", "judges", "ruth", "samuel",
        "kings", "chronicles", "ezra", "nehemiah", "esther", "job", "psalms", "proverbs", "ecclesiastes",
        "song of solomon", "isaiah", "jeremiah", "lamentations", "ezekiel", "daniel", "hosea", "joel",
        "amos", "obadiah", "jonah", "micah", "nahum", "habakkuk", "zephaniah", "haggai", "zechariah",
        "malachi", "matthew", "mark", "luke", "john", "acts", "romans", "corinthians", "galatians",
        "ephesians", "philippians", "colossians", "thessalonians", "timothy", "titus", "philemon",
        "hebrews", "james", "peter", "john", "jude", "revelation"
    ]

def find_references_with_dash(verses):
    """Find verses that have a dash, indicating a range of verses."""
    return [verse for verse in verses if '-' in verse]

def get_chapter_and_book(reference):
    """Extract the book and chapter from a verse reference."""
    parts = reference.rsplit(' ', 1)
    chapter_and_verse = parts[-1]
    chapter = chapter_and_verse.split(':')[0]
    book = ' '.join(parts[:-1])
    return book, chapter

def search_transcript_for_verse(text, book_name, chapter):
    """Search the transcript for the book name, and then find chapter and verse."""
    book_name_without_order = extract_book_name(book_name)
    if book_name_without_order is None:
        print(f"Warning: Could not extract book name from '{book_name}'")
        return None
    
    book_name_regex = re.compile(re.escape(book_name_without_order), re.IGNORECASE)
    match = book_name_regex.search(text)
    
    if match:
        following_text = text[match.end():].strip()
        words = re.findall(r'\b\d+\b', following_text)
        
        if len(words) >= 2:
            chapter_number = words[0]
            verse_number = words[1]
            
            if chapter_number == chapter:
                return verse_number
            
    return None

def update_verses(excerpts):
    evaluator = Evaluate()
    updated_excerpts = []

    excerpts_cnt = len(excerpts)
    cnt = 0
    for excerpt in excerpts:
        cnt += 1
        complete_percent = round((cnt / excerpts_cnt) * 100, 0)
        
        # Create the status bar
        bar_length = 50  # Length of the status bar
        filled_length = int(bar_length * cnt // excerpts_cnt)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        
        # Print the status bar
        sys.stdout.write(f'\r|{bar}| {complete_percent}% Complete')
        sys.stdout.flush()

        dash_verses = find_references_with_dash(excerpt["verses"])

        if not dash_verses:
            continue

        text = excerpt["transcript"]
        evaluator_verses = evaluator.get_verses(text, top=1500)["reference"]

        for dash_verse in dash_verses:
            book, chapter = get_chapter_and_book(dash_verse)
            specific_verses = [
                verse for verse in evaluator_verses 
                if verse.lower().startswith(book.lower()) and get_chapter_and_book(verse)[1] == chapter
            ]
            # print(f"Specific verses: {specific_verses}")

            # Search transcript for verse reference
            found_verse = search_transcript_for_verse(text, book, chapter)
            # print(f"Found verse: {found_verse}")
            if found_verse:
                found_reference = f"{book} {chapter}:{found_verse}"
                # print(f"Found reference: {found_reference}")
                if found_reference in specific_verses:
                    first_specific_verse = found_reference
                else:
                    first_specific_verse = specific_verses[0] if specific_verses else None
            else:
                first_specific_verse = specific_verses[0] if specific_verses else None

            if first_specific_verse and first_specific_verse not in excerpt["verses"]:
                excerpt["verses"] = [v for v in excerpt["verses"] if v != dash_verse] + [first_specific_verse]

        updated_excerpts.append(excerpt)

    return updated_excerpts

def main(input_file, output_file):
    with open(input_file, 'r') as f:
        excerpts = json.load(f)

    excerpts_cnt = len(excerpts)
    print(f"Found {excerpts_cnt} excerpts")

    updated_excerpts = update_verses(excerpts)

    with open(output_file, 'w') as f:
        json.dump(updated_excerpts, f, indent=4)

if __name__ == "__main__":
    input_file = 'whole-chapter-excerpts.json'  # Replace with your input file path
    output_file = 'replaced-whole-chapter-excerpts.json'  # Replace with your output file path
    main(input_file, output_file)
