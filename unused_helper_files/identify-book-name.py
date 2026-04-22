import re

def extract_book_name(reference):
    # Remove book order (e.g., "1", "2", "3") from the start of the reference
    book_names = get_book_names()
    reference = re.sub(r'^[1-3]\s+', '', reference.lower())
    
    # Iterate over the book names and find the first match
    for book in book_names:
        if reference.startswith(book):
            return book.title()

    # If no match is found, return None
    return None

# List of book names
def get_book_names():
    return [
        "genesis", "exodus", "leviticus", "numbers", "deuteronomy", "joshua", "judges", "ruth", "samuel",
        "kings", "chronicles", "ezra", "nehemiah", "esther", "job", "psalms", "proverbs", "ecclesiastes",
        "song of solomon", "isaiah", "jeremiah", "lamentations", "ezekiel", "daniel", "hosea", "joel",
        "amos", "obadiah", "jonah", "micah", "nahum", "habakkuk", "zephaniah", "haggai", "zechariah",
        "malachi", "matthew", "mark", "luke", "john", "acts", "romans", "corinthians", "galatians",
        "ephesians", "philippians", "colossians", "thessalonians", "timothy", "titus", "philemon",
        "hebrews", "james", "peter", "john", "jude", "revelation"
    ]

# Examples of usage
references = [
    "Proverbs 27:1-20",
    "Song of Solomon 1:1-19",
    "3 John 1:1-6",
    "1 Peter 1:1",
    "1 Chronicles 5:6",
    "Proverbs",
    "2 John",
    "Song of Solomon"
]

for ref in references:
    book_name = extract_book_name(ref)
    print(f"Original Reference: {ref} -> Extracted Book Name: {book_name}")
