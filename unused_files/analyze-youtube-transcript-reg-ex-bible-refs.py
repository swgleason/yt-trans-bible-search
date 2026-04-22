import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound

# Define patterns to capture specific phrases and Bible references
patterns = {
    'bible_book': re.compile(r'\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|Samuel|Kings|Chronicles|Ezra|Nehemiah|Esther|Psalms?|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|Corinthians|Galatians|Ephesians|Philippians|Colossians|Thessalonians|Timothy|Titus|Philemon|Hebrews|James|Peter|Jude|Revelation)\b', re.IGNORECASE),
    'bible_reference': re.compile(r'\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|Samuel|Kings|Chronicles|Ezra|Nehemiah|Esther|Psalms?|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|Corinthians|Galatians|Ephesians|Philippians|Colossians|Thessalonians|Timothy|Titus|Philemon|Hebrews|James|Peter|Jude|Revelation)(\s+chapter)?\s+\d+(:\d+(-\d+)?)?\b', re.IGNORECASE),
    'chapter': re.compile(r'\bchapter\s+(\d+)\b', re.IGNORECASE),
    'verse': re.compile(r'\bverse\s+(\d+)\b', re.IGNORECASE),
    'book_of_job': re.compile(r'\bbook of job\b', re.IGNORECASE),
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

CONTEXT_WINDOW = 15

def extract_transcript(video_id):
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        return transcript
    except TranscriptsDisabled:
        print(f"Transcripts are disabled for the video https://www.youtube.com/watch?v={video_id}!")
    except NoTranscriptFound:
        print(f"No transcripts found for the video https://www.youtube.com/watch?v={video_id}!")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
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
    mins, secs = divmod(seconds, 60)
    return f"{int(mins)}:{int(secs):02d}"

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

def extract_bible_references(text):
    bible_references = []
    patterns = [
        re.compile(r'\b(\d?\s?[a-zA-Z]+)\s*(\d{1,3}):(\d{1,3})(?:[-,](\d{1,3}))?\b'),  # e.g., John 3:16, 2 Timothy 2:1-2
        re.compile(r'\b(\d?\s?[a-zA-Z]+)\s*(chapter|chap)\s*(\d{1,3})\b', re.IGNORECASE),  # e.g., John chapter 3
        re.compile(r'\b(\d?\s?[a-zA-Z]+)\s*(\d{1,3})(?:\s*verse\s*(\d{1,3}))?\b', re.IGNORECASE),  # e.g., John 3 verse 16, John 3
        re.compile(r'\b(\d?\s?[a-zA-Z]+)\s*(\d{1,3})(?:[:\s](\d{1,3})(?:[-,](\d{1,3}))?)?\b')  # e.g., John 3:16-18, John 3 16-18
    ]
    
    for pattern in patterns:
        matches = pattern.findall(text)
        for match in matches:
            if len(match) == 4:
                book, chapter, verse, end_verse = match
                if end_verse:
                    bible_references.append(f"{book} {chapter}:{verse}-{end_verse}")
                else:
                    bible_references.append(f"{book} {chapter}:{verse}")
            elif len(match) == 3:
                book, chapter, verse = match
                bible_references.append(f"{book} {chapter}:{verse}")
            elif len(match) == 2:
                book, chapter = match
                bible_references.append(f"{book} {chapter}")
            elif len(match) == 1:
                book = match[0]
                bible_references.append(book)
    return bible_references


def display_findings(findings):
    for text, pattern_name, timestamp, context in findings:
        formatted_timestamp = format_timestamp(timestamp)
        bible_references = extract_bible_references(context)
        print(f"Matched Text: '{text}'")
        print(f"Pattern: {pattern_name}")
        print(f"Timestamp: {formatted_timestamp}")
        print(f"Context: {context.strip()}")
        if bible_references:
            print(f"Bible References Found: {', '.join(bible_references)}")
        print("-" * 40)

def main():
    video_id = "4C5KwYdCz9o"
    transcript = extract_transcript(video_id)
    
    if transcript:
        findings = analyze_transcript(transcript, patterns)
        findings = process_duplicates(findings)
        display_findings(findings)

if __name__ == "__main__":
    main()
