import sys
import requests
from bs4 import BeautifulSoup
import re
import urllib.parse
from collections import Counter
import random

books = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
    "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel",
    "Amos", "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi",
    "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon",
    "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation"
]


pattern = re.compile(
    r'^(?:' +
    '|'.join(re.escape(book) for book in books) +
    r') \d+:\d+(?:-\d+)?$',
    re.IGNORECASE
)

def validate_bible_verse(reference):
    return bool(pattern.match(reference))

def search_for_bible_verses(transcript_excerpt, engine):
    query = urllib.parse.quote(transcript_excerpt)
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    
    if engine == "google":
        url = f"https://www.google.com/search?q={query}"
    elif engine == "bing":
        url = f"https://www.bing.com/search?q={query}"
    # elif engine == "duckduckgo":
    #     url = f"https://html.duckduckgo.com/html/?q={query}"
    # elif engine == "ecosia":
    #     url = f"https://www.ecosia.org/search?q={query}"
    # elif engine == "qwant":
    #     url = f"https://www.qwant.com/?q={query}"
    elif engine == "mojeek":
        url = f"https://www.mojeek.com/search?q={query}"
    elif engine == "alltheinternet":
        url = f"https://www.alltheinternet.com/?q={query}"
    # elif engine == "entireweb":
    #     url = f"https://search.entireweb.com/search?q={query}"
    # elif engine == "kiddle":
    #     url = f"https://www.kiddle.co/s.php?q={query}"
    # elif engine == "devol":
    #     url = f"https://librey.devol.it/search.php?q={query}"
    # elif engine == "lycos":
    #     url = f"https://search.lycos.com/web/?q={query}"
    # elif engine == "marginalia":
    #     url = f"https://search.marginalia.nu/search?query={query}"
    elif engine == "metager":
        url = f"https://metager.org/meta/meta.ger3?eingabe={query}"
    # elif engine == "openmd":
    #     url = f"https://openmd.com/search?q={query}"
    # elif engine == "qmamu":
    #     url = f"https://www.qmamu.com/search?q={query}"
    # elif engine == "resulthunter":
    #     url = f"https://resulthunter.com/search?engine=1&q={query}"
    # elif engine == "rightdao":
    #     url = f"https://rightdao.com/search?q={query}"
    # elif engine == "searchalot":
    #     url = f"https://www.searchalot.com/?q={query}"
    # elif engine == "swisscows":
    #     url = f"https://swisscows.com/en/web?query={query}"
    # elif engine == "tadadoo":
    #     url = f"https://www.tadadoo.com/search?engine=7&q={query}"
    # elif engine == "wackysafe":
    #     url = f"https://wackysafe.com/#kidswebsearch?={query}"
    elif engine == "wiby":
        url = f"https://wiby.me/?q={query}"
    # elif engine == "zapmeta":
    #     url = f"https://www.zapmeta.com/search?q={query}"
    # elif engine == "4search":
    #     url = f"https://www.4search.com/channel/all/search?q={query}"
    # elif engine == "ask":
    #     url = f"https://www.ask.com/web?q={query}"
    # elif engine == "carrot2":
    #     url = f"https://search.carrot2.org/#/search/web/{query}"
    # elif engine == "openverse":
    #     url = f"https://openverse.org/search/?q={query}"
    else:
        raise ValueError(f"Unsupported search engine: {engine}")

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')

    pattern = r'\b(?:(?:[1-3]\s?)?[A-Za-z]+\.?\s?\d+:\d+(?:-\d+)?)\b'
    
    page_text = soup.get_text()
    verses = re.findall(pattern, page_text)

    return verses

def get_most_frequent_verse(verses):
    if not verses:
        return None
    
    verse_counts = Counter(verses)
    most_common_verse = verse_counts.most_common(1)[0]
    
    return most_common_verse[0]  # Return only the verse reference, not the count

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Please provide a transcript chunk as a command-line argument.")
        sys.exit(1)

    transcript_chunk = ' '.join(sys.argv[1:])
    
    # engines = ["google", "bing", "duckduckgo", "ecosia", "qwant", "mojeek", "alltheinternet", "entireweb", "kiddle", "devol", "lycos", "marginalia", "metager", "openmd", "qmamu", "resulthunter", "rightdao", "searchalot", "swisscows", "tadadoo", "wackysafe", "wiby", "zapmeta", "4search"]
    engines = ["google", "bing", "mojeek", "alltheinternet", "metager", "wiby"]
    chosen_engine = random.choice(engines)
    
    # print(f"Searching using {chosen_engine.capitalize()}...")

    try:
        verses = search_for_bible_verses(transcript_chunk, chosen_engine)

        if verses:
            most_frequent = get_most_frequent_verse(verses)
            if validate_bible_verse(most_frequent):
                print(f"{most_frequent} powered by {chosen_engine.capitalize()}")
            else:
                print(f"Invalid Bible verse references ({most_frequent}) found {chosen_engine.capitalize()}.")
        else:
            print(f"No Bible verse references found by {chosen_engine.capitalize()}.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")


# import sys
# import requests
# from bs4 import BeautifulSoup
# import re
# import urllib.parse
# from collections import Counter

# def search_google_for_bible_verses(transcript_excerpt):
#     query = urllib.parse.quote(transcript_excerpt)
#     url = f"https://www.google.com/search?q={query}"

#     headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
#     response = requests.get(url, headers=headers)

#     soup = BeautifulSoup(response.text, 'html.parser')

#     pattern = r'\b(?:(?:[1-3]\s?)?[A-Za-z]+\.?\s?\d+:\d+(?:-\d+)?)\b'
    
#     page_text = soup.get_text()
#     verses = re.findall(pattern, page_text)

#     return verses

# def get_most_frequent_verse(verses):
#     if not verses:
#         return None
    
#     verse_counts = Counter(verses)
#     most_common_verse = verse_counts.most_common(1)[0]
    
#     return most_common_verse[0]  # Return only the verse reference, not the count

# if __name__ == "__main__":
#     if len(sys.argv) < 2:
#         print("Please provide a transcript chunk as a command-line argument.")
#         sys.exit(1)

#     transcript_chunk = ' '.join(sys.argv[1:])
#     verses = search_google_for_bible_verses(transcript_chunk)

#     if verses:
#         most_frequent = get_most_frequent_verse(verses)
#         print(most_frequent)
#     else:
#         print("No Bible verse references found.")