import re
import requests
import random
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
import sys
import subprocess
from multi_bible_search import BibleSearch
import os
sys.path.append(os.path.abspath('./bible-verse-search-app'))
from model import Evaluate
import pythonbible as bible
import ast
import json
from pytube import YouTube, exceptions
import logging_module
from yt_json import find_or_create_json
from datetime import datetime
import time
import logging
from urllib.error import HTTPError

youtubeDetailsFilename = find_or_create_json()

# Define patterns to capture specific phrases and Bible references
patterns = {
    'bible_book': re.compile(r'\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|Samuel|Kings|Chronicles|Ezra|Nehemiah|Esther|Psalms|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|Corinthians|Galatians|Ephesians|Philippians|Colossians|Thessalonians|Timothy|Titus|Philemon|Hebrews|James|Peter|Jude|Revelation)\b', re.IGNORECASE),
    'bible_reference': re.compile(r'\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|Samuel|Kings|Chronicles|Ezra|Nehemiah|Esther|Psalms|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|Corinthians|Galatians|Ephesians|Philippians|Colossians|Thessalonians|Timothy|Titus|Philemon|Hebrews|James|Peter|Jude|Revelation) chapter \d+ verse \d+\b', re.IGNORECASE),
    'book_of_job': re.compile(r'\bbook of job\b', re.IGNORECASE),
    'chapter': re.compile(r'\bchapter\b', re.IGNORECASE),
    'verse': re.compile(r'\bverse\b', re.IGNORECASE),
    'job_chapter': re.compile(r'\bjob chapter\b', re.IGNORECASE),
    'job_number': re.compile(r'\bjob\s([1-9]|[1-3][0-9]|4[0-2])\b', re.IGNORECASE),
    'new_testament': re.compile(r'\bnew testament\b', re.IGNORECASE),
    'old_testament': re.compile(r'\bold testament\b', re.IGNORECASE),
    'jesus_said': re.compile(r'\bjesus said\b', re.IGNORECASE),
    'the_bible_says': re.compile(r'\bthe bible says\b', re.IGNORECASE),
    'the_bible_said': re.compile(r'\bthe bible said\b', re.IGNORECASE),
    'the_scripture_says': re.compile(r'\bthe scripture says\b', re.IGNORECASE),
    'eth_words': re.compile(r'\b\w+eth\b', re.IGNORECASE),
    'thou': re.compile(r'\bthou\b', re.IGNORECASE),
    'thy': re.compile(r'\bthy\b', re.IGNORECASE),
    'thee': re.compile(r'\bthee\b', re.IGNORECASE),
    'ye': re.compile(r'\bye\b', re.IGNORECASE),
    'hath': re.compile(r'\bhath\b', re.IGNORECASE),
    'saith': re.compile(r'\bsaith\b', re.IGNORECASE),
    'judah': re.compile(r'\bjudah\b', re.IGNORECASE)
}

# Define patterns to be prioritized for duplicates handling
priority_patterns = {
    'bible_reference': patterns['bible_reference'],
    'bible_book': patterns['bible_book'],
    'book_of_job': patterns['book_of_job'],
    'chapter': patterns['chapter'],
    'verse': patterns['verse']
}

scripture_quotation_prefixes = {
    "jesus_said": "jesus said",
    "the_bible_says": "the bible says",
    "the_bible_said": "the bible said",
    "the_scripture_says": "the scripture says"
}

kjv_unique_popular_words = {
    'thou': "thou",
    'thy': "thy",
    'thee': "thee",
    'ye': "ye",
    'hath': "hath",
    'saith': "saith",
    'judah': "judah"
}

CONTEXT_WINDOW = 50

def safe_get_nested(data, keys, default=None):
    for key in keys:
        if isinstance(data, dict) and key in data:
            data = data[key]
        elif isinstance(data, list) and isinstance(key, int) and len(data) > key:
            data = data[key]
        else:
            return default
    return data

def parse_youtube_date(date_text):
    formats = [
        '%b %d, %Y',      # "Jan 15, 2023"
        '%d %b %Y',       # "15 Jan 2023"
        '%Y-%m-%d',       # "2023-01-15"
        '%m/%d/%Y',       # "01/15/2023"
    ]
    
    # Clean the date text
    clean_date = date_text.replace('Published on ', '').replace('Premiered on ', '').strip()
    
    for fmt in formats:
        try:
            return datetime.strptime(clean_date, fmt)
        except ValueError:
            continue
    
    logging.warning(f"Could not parse date: {date_text}")
    return datetime.now()

def make_request_with_backoff(url, params, headers, max_retries=0):
    for attempt in range(max_retries):
        try:
            # Add random delay to avoid synchronized requests
            time.sleep(random.uniform(1, 3))
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 429:  # Rate limited
                wait_time = 2 ** attempt + random.uniform(0, 1)
                logging.warning(f"Rate limited, waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                continue
                
            response.raise_for_status()
            return response
            
        except requests.RequestException as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 ** attempt)
    
    raise Exception("Max retries exceeded")

def get_video_info_from_innertube(video_id):
    """
    Get video information using YouTube's InnerTube API
    """
    url = "https://www.youtube.com/watch"
    params = {"v": video_id, "app": "desktop"}

    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]
    
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    
    try:
        response = make_request_with_backoff(url, params, headers)
        
        # Extract ytInitialData from the response
        ytInitialDataPatterns = [
            r'var\s+ytInitialData\s*=\s*({.+?});',
            r'ytInitialData\s*=\s*({.+?});',
            r'window\["ytInitialData"\]\s*=\s*({.+?});'
        ]

        data_match = None
        for pattern in ytInitialDataPatterns:
            data_match = re.search(pattern, response.text)
            if data_match:
                break
        if not data_match:
            raise ValueError("Could not find ytInitialData")
            
        data = json.loads(data_match.group(1))
        
        # Extract video details
        video_data = safe_get_nested(data, ['contents', 'twoColumnWatchNextResults', 'results', 'results', 'contents', 0, 'videoPrimaryInfoRenderer'])
        if not video_data:
            raise ValueError("Could not find video data structure")
        channel_data = safe_get_nested(data, ['contents', 'twoColumnWatchNextResults', 'results', 'results', 'contents', 1, 'videoSecondaryInfoRenderer'])
        if not channel_data:
            raise ValueError("Could not find channel data structure")

        title = video_data['title']['runs'][0]['text']
        channel_name = channel_data['owner']['videoOwnerRenderer']['title']['runs'][0]['text']
        
        # Extract and parse date
        date_text = video_data['dateText']['simpleText']
        # Convert date text to datetime object (you might need to adjust this based on the format)
        try:
            publish_date = datetime.strptime(date_text.split('on ')[-1], '%b %d, %Y')
        except:
            publish_date = parse_youtube_date(date_text)  # fallback to current date if parsing fails
            
        return title, channel_name, publish_date
        
    except Exception as e:
        logging.error(f"Error getting video info: {str(e)}")
        return None, None, None

from dotenv import load_dotenv
load_dotenv()

def get_video_details_api(video_id, api_key=os.environ.get('YOUTUBE_API_KEY')):
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        'part': 'snippet',
        'id': video_id,
        'key': api_key
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if 'items' in data and data['items']:
        snippet = data['items'][0]['snippet']
        return snippet['title'], snippet['channelTitle'], snippet['publishedAt']
    
    return None, None, None

def get_youtube_video_details(youtube_id, max_retries=0, initial_delay=2):
    """
    Get YouTube video details with fallback methods and retry logic
    """
    delay = initial_delay
    
    for attempt in range(max_retries):
        try:
            # Try InnerTube API first
            title, channel_name, publish_date = get_video_info_from_innertube(youtube_id)
            
            if all([title, channel_name, publish_date]):
                date_only = publish_date.strftime("%Y-%m-%d")
                logging.info(f"Successfully retrieved video details using InnerTube API")
                print(f"\n##### YOUTUBE_DESCRIPTION - {date_only} :: {title} :: {channel_name}\n")
                return title, channel_name, publish_date
                
            # Fallback to pytube if InnerTube fails
            url = f'https://www.youtube.com/watch?v={youtube_id}'
            yt = YouTube(url)
            
            title = yt.title
            channel_name = yt.author
            publish_date = yt.publish_date or datetime.now()

            # Make sure publish_date is datetime before returning
            if isinstance(publish_date, str):
                try:
                    publish_date = datetime.strptime(publish_date, '%Y-%m-%d')
                except:
                    publish_date = datetime.now()
            
            if all([title, channel_name, publish_date]):
                date_only = publish_date.strftime("%Y-%m-%d")
                logging.info(f"Successfully retrieved video details using pytube")
                print(f"\n##### YOUTUBE_DESCRIPTION - {date_only} :: {title} :: {channel_name}\n")
                return title, channel_name, publish_date
                
            raise ValueError("Failed to retrieve complete video details")
            
        except Exception as e:
            logging.error(f"Attempt {attempt + 1} failed: {str(e)}")
            
            if attempt < max_retries - 1:
                logging.info(f"Retrying in {delay} seconds... (Attempt {attempt + 2} of {max_retries})")
                time.sleep(delay)
                delay *= 2
            else:
                logging.error(f"Failed to retrieve video details after {max_retries} attempts")
                return None, None, None

def verify_video_id(video_id):
    """Verify if the provided video ID is valid"""
    if not video_id:
        return False
    youtube_id_pattern = r'^[A-Za-z0-9_-]{11}$'
    return bool(re.match(youtube_id_pattern, video_id))

def update_youtube_details(youtube_id, title, producer, publish_date, excerpts, verses, json_file_path):
    if isinstance(publish_date, str):
        try:
            # Try to parse if it's a string
            publish_date = datetime.strptime(publish_date, '%Y-%m-%d')
        except ValueError:
            try:
                # Try other common formats
                publish_date = datetime.strptime(publish_date, '%b %d, %Y')
            except ValueError:
                # Fallback to current date
                publish_date = datetime.now()
                logging.warning(f"Could not parse date string: {publish_date}, using current date")

    formatted_date = publish_date.strftime("%Y-%m-%d")

    try:
        # Read the existing JSON data
        with open(json_file_path, 'r') as file:
            youtube_details = json.load(file)
    except FileNotFoundError:
        # If the file does not exist, create an empty dictionary
        youtube_details = {}

    # Update or add the entry
    youtube_details[youtube_id] = {
        "title": title,
        "producer": producer,
        "publish_date": formatted_date,
        "excerpts": excerpts,
        # "ai_summary": ai_summary,
        "verses": verses
    }

    # Write the updated JSON data back to the file
    with open(json_file_path, 'w') as file:
        json.dump(youtube_details, file)

def is_key_in_prefixes(input_string):    
    return input_string in scripture_quotation_prefixes

def is_key_in_popular(input_string):
    return input_string in kjv_unique_popular_words

def extract_transcript(video_id, max_retries=0, initial_delay=2):
    """
    Extract transcript with retry logic and better error handling.
    
    Args:
        video_id (str): YouTube video ID
        max_retries (int): Maximum number of retry attempts
        initial_delay (int): Initial delay between retries in seconds
    """
    delay = initial_delay
    
    for attempt in range(max_retries):
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            logging.info(f"Successfully retrieved transcript on attempt {attempt + 1}")
            return transcript
            
        except TranscriptsDisabled:
            logging.error(f"Transcripts are disabled for video {video_id}")
            return None
            
        except NoTranscriptFound:
            logging.error(f"No transcripts found for video {video_id}")
            return None
            
        except Exception as e:
            logging.error(f"Attempt {attempt + 1} failed: {str(e)}")
            
            if attempt < max_retries - 1:
                logging.info(f"Retrying in {delay} seconds... (Attempt {attempt + 2} of {max_retries})")
                time.sleep(delay)
                delay *= 2
            else:
                logging.error(f"Failed to retrieve transcript after {max_retries} attempts")
                return None

def find_patterns_in_text(text, text_to_timestamp, patterns, context_window=CONTEXT_WINDOW):
    findings = []
    words = text.split()
    for pattern_name, pattern in patterns.items():
        matches = pattern.finditer(text)
        for match in matches:
            start, end = match.span()
            matched_text = match.group()
            
            # Find the correct timestamp
            timestamp = min(text_to_timestamp.items(), key=lambda x: abs(x[0] - start))[1]
            
            # Find context around the match
            start_word_index = max(0, text[:start].count(' ') - context_window)
            end_word_index = min(len(words), text[:end].count(' ') + context_window)
            context = ' '.join(words[start_word_index:end_word_index])
            
            findings.append((matched_text, pattern_name, timestamp, context))
    return findings

def analyze_transcript(transcript, patterns):
    findings = []
    full_text = ""
    text_to_timestamp = {}
    current_position = 0
    
    for entry in transcript:
        text = entry['text']
        timestamp = entry['start']
        text_length = len(text)
        text_to_timestamp[current_position] = timestamp
        full_text += text + " "
        current_position += text_length + 1  # +1 for the space

    findings.extend(find_patterns_in_text(full_text, text_to_timestamp, patterns))
    return findings

def format_timestamp(seconds):
    hrs, secs = divmod(seconds, 3600)
    mins, secs = divmod(secs, 60)
    return f"{int(hrs):02d}:{int(mins):02d}:{int(secs):02d}"

def is_duplicate(timestamp_group):
    for i in range(1, len(timestamp_group)):
        if timestamp_group[i] - timestamp_group[i-1] > 10:
            return False
    return True

def prioritize_chunks(chunks):
    priorities = {
        'bible_reference': 1,
        'bible_book': 2,
        'book_of_job': 3,
        'chapter': 4,
        'verse': 5
    }
    prioritized_chunks = [chunk for chunk in chunks if chunk[1] in priorities]
    if prioritized_chunks:
        prioritized_chunks.sort(key=lambda x: priorities.get(x[1], float('inf')))
        return prioritized_chunks[0]
    return chunks[len(chunks) // 2]  # Return the middle chunk if no prioritized patterns found

def process_duplicates(findings):
    if not findings:
        return []

    findings.sort(key=lambda x: x[2])
    processed_findings = []
    temp_group = [findings[0]]

    for i in range(1, len(findings)):
        if findings[i][2] - temp_group[-1][2] <= 10:
            temp_group.append(findings[i])
        else:
            if is_duplicate([chunk[2] for chunk in temp_group]):
                processed_findings.append(prioritize_chunks(temp_group))
            else:
                processed_findings.extend(temp_group)
            temp_group = [findings[i]]

    if temp_group:
        if is_duplicate([chunk[2] for chunk in temp_group]):
            processed_findings.append(prioritize_chunks(temp_group))
        else:
            processed_findings.extend(temp_group)

    return processed_findings

def find_text_after_substring(main_string, substring, word_limit=None):
    main_string_lower = main_string.lower()
    index = main_string_lower.find(substring)
    if index != -1:
        result = main_string[index + len(substring):].strip()
        if word_limit:
            words = result.split()
            return ' '.join(words[:word_limit])
        else:
            return result
    else:
        return main_string

def find_context(text, target_word, num_words_before=7, num_words_after=7):
    # Convert to lowercase for case-insensitive search
    text_lower = text.lower()
    target_word_lower = target_word.lower()
    
    # Find the target word
    word_index = text_lower.find(target_word_lower)
    
    if word_index == -1:
        return text  # Word not found
    
    # Split the text into words
    words = re.findall(r'\S+', text)
    
    # Find the index of the target word in the list of words
    target_index = next(i for i, word in enumerate(words) if target_word_lower in word.lower())
    
    # Calculate start and end indices
    start = max(0, target_index - num_words_before)
    end = min(len(words), target_index + num_words_after + 1)
    
    # Join the relevant words
    result = ' '.join(words[start:end])
    
    return result

def find_common_verses(result1, result2, threshold=0.50):
    # Convert result1 to a set
    references1 = set(result1[0:25])
    
    # Create a list of tuples (reference, similarity) from result2, filtered by threshold
    references2 = [(item['reference'], item['similarity']) for item in result2 if item['similarity'] > threshold]
    
    # Find common references and keep their similarities
    common_verses = [item for item in references2 if item[0] in references1]
    
    # Sort by similarity in descending order and get the top match
    if common_verses:
        top_match = max(common_verses, key=lambda x: x[1])
        return top_match[0]  # Return only the reference
    else:
        return ""

def search_bible(text):
    searcher_verses = searcher.search(text)
    evaluator_verses = evaluator.get_verses(text, top=25)
    return find_common_verses(searcher_verses, evaluator_verses)

def find_bible_references(text):
    # Get all references in the text
    references = bible.get_references(text)
    
    # Filter out multi-chapter references
    same_chapter_references = [
        ref for ref in references if ref.start_chapter == ref.end_chapter
    ]
    
    # Format each reference individually
    formatted_references = [
        bible.format_scripture_references([ref]) for ref in same_chapter_references
    ]
    
    return formatted_references

def add_if_not_exists(arr, item):
    if item not in arr:
        arr.append(item)
    return arr

def add_unique_elements(source_array, target_array):
    for item in source_array:
        add_if_not_exists(target_array, item)
    return target_array

def get_chapter_and_book(reference):
    """Extract the book and chapter from a verse reference."""
    parts = reference.rsplit(' ', 1)
    chapter_and_verse = parts[-1]
    chapter = chapter_and_verse.split(':')[0]
    book = ' '.join(parts[:-1])
    return book, chapter

def find_references_with_dash(verses):
    """Find verses that have a dash, indicating a range of verses."""
    return [verse for verse in verses if '-' in verse]

def extract_references(data):
    references = []
    for obj in data:
        if 'reference' in obj:
            references.append(obj['reference'])
    return references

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

def replace_whole_chapter_with_specific_verse(bible_references, context):
    dash_verses = find_references_with_dash(bible_references)

    if not dash_verses:
        return bible_references

    evaluator_verses = extract_references(evaluator.get_verses(context, top=1500))

    for dash_verse in dash_verses:
        book, chapter = get_chapter_and_book(dash_verse)
        specific_verses = [
            verse for verse in evaluator_verses 
            if verse.lower().startswith(book.lower()) and get_chapter_and_book(verse)[1] == chapter
        ]

        # Search transcript for verse reference
        found_verse = search_transcript_for_verse(context, book, chapter)
        if found_verse:
            found_reference = f"{book} {chapter}:{found_verse}"
            if found_reference in specific_verses:
                first_specific_verse = found_reference
            else:
                first_specific_verse = specific_verses[0] if specific_verses else None
        else:
            first_specific_verse = specific_verses[0] if specific_verses else None

        if first_specific_verse:
            bible_references = [
                first_specific_verse if reference == dash_verse else reference 
                for reference in bible_references
            ]
            # Remove duplicates
            bible_references = list(dict.fromkeys(bible_references))

    return bible_references

def determine_search_context(pattern_name, context):
    if is_key_in_prefixes(pattern_name):
        return find_text_after_substring(context, scripture_quotation_prefixes[pattern_name], 15)
    elif is_key_in_popular(pattern_name):
        return find_context(context, kjv_unique_popular_words[pattern_name])
    return context

def main():
    if len(sys.argv) < 2:
        logging.error("Usage: python script.py <YOUTUBE_ID>")
        sys.exit(1)

    video_id = sys.argv[1]
    
    if not verify_video_id(video_id):
        logging.error(f"Invalid YouTube video ID format: {video_id}")
        sys.exit(1)
    
    # Retrieve video details
    result = get_video_details_api(video_id)
    if not result or len(result) != 3:
        logging.warning(f"YouTube details not found or incomplete for {video_id}")
        return
    title, producer, publish_date = result
    if not all([title, producer, publish_date]):
        logging.error("Unable to retrieve complete video details")
        sys.exit(1)

    # Initialize transcript data
    transcript = extract_transcript(video_id)
    found_scriptures = []
    excerpts = []

    # Process transcript if available
    if transcript:
        global evaluator
        evaluator = Evaluate()
        global searcher
        searcher = BibleSearch()
        searcher.load_all()
        
        findings = analyze_transcript(transcript, patterns)
        unique_findings = process_duplicates(findings)
        
        for finding in unique_findings:
            excerpt_verses = []
            text, pattern_name, timestamp, context = finding
            search_context = determine_search_context(pattern_name, context)
            formatted_timestamp = format_timestamp(timestamp)
            print(f"[{formatted_timestamp}] ({pattern_name}) {text}: {context}")

            try:
                bible_references = find_bible_references(search_context)
            except:
                print("No references found.")
            else:
                bible_references = replace_whole_chapter_with_specific_verse(bible_references, context)
                add_unique_elements(bible_references, found_scriptures)
                excerpt_verses = bible_references

            found_verse = search_bible(search_context)
            if found_verse:
                add_if_not_exists(found_scriptures, found_verse)
                add_unique_elements([found_verse], excerpt_verses)

            excerpts.append({
                "pattern_name": pattern_name,
                "location": formatted_timestamp,
                "transcript": context,
                "verses": excerpt_verses
            })
            print()
        
        print()
        print(f"##### {len(unique_findings)} findings")
        print(f"##### {found_scriptures}")
        print()

    # Update YouTube details regardless of transcript presence
    update_youtube_details(video_id, title, producer, publish_date, excerpts, found_scriptures, youtubeDetailsFilename)

if __name__ == "__main__":
    main()
