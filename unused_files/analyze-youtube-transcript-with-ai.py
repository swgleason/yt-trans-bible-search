import re
import torch
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from transformers import GPTNeoForCausalLM, GPT2Tokenizer

# Define patterns to capture specific phrases and Bible references
patterns = {
    # Bible Reference Words
    'bible_book': re.compile(r'\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|Samuel|Kings|Chronicles|Ezra|Nehemiah|Esther|Psalms|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|Corinthians|Galatians|Ephesians|Philippians|Colossians|Thessalonians|Timothy|Titus|Philemon|Hebrews|James|Peter|Jude|Revelation)\b', re.IGNORECASE),
    'book_of_job': re.compile(r'\bbook of job\b', re.IGNORECASE),
    'job_chapter': re.compile(r'\bjob chapter\b', re.IGNORECASE),
    'job_number': re.compile(r'\bjob\s([1-9]|[1-3][0-9]|4[0-2])\b', re.IGNORECASE),
    'chapter': re.compile(r'\bchapter\b', re.IGNORECASE),
    'verse': re.compile(r'\bverse\b', re.IGNORECASE),
    'new_testament': re.compile(r'\bnew testament\b', re.IGNORECASE),
    'old_testament': re.compile(r'\bold testament\b', re.IGNORECASE),
    # Common Scripture Citations
    'jesus_said': re.compile(r'\bjesus said\b', re.IGNORECASE),
    'the_bible_says': re.compile(r'\bthe bible says\b', re.IGNORECASE),
    'the_bible_said': re.compile(r'\bthe bible said\b', re.IGNORECASE),
    'the_scripture_says': re.compile(r'\bthe scripture says\b', re.IGNORECASE),
    # Unique Popular King James Words
    'eth_words': re.compile(r'\b\w+eth\b', re.IGNORECASE),
    'thou': re.compile(r'\bthou\b', re.IGNORECASE),
    'thy': re.compile(r'\bthy\b', re.IGNORECASE),
    'thee': re.compile(r'\bthee\b', re.IGNORECASE),
    'ye': re.compile(r'\bye\b', re.IGNORECASE),
    'hath': re.compile(r'\bhath\b', re.IGNORECASE),
    'saith': re.compile(r'\bsaith\b', re.IGNORECASE),
    'judah': re.compile(r'\bjudah\b', re.IGNORECASE)
}

CONTEXT_WINDOW = 50

# Initialize GPT-Neo model and tokenizer
model_name = "EleutherAI/gpt-neo-125M"
model = GPTNeoForCausalLM.from_pretrained(model_name)
tokenizer = GPT2Tokenizer.from_pretrained(model_name)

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

def identify_verse_and_insights(context):
    # Improved regex for Bible reference extraction
    # bible_ref_pattern = r'\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1\s?Samuel|2\s?Samuel|1\s?Kings|2\s?Kings|1\s?Chronicles|2\s?Chronicles|Ezra|Nehemiah|Esther|Job|Psalms?|Proverbs|Ecclesiastes|Song\s?of\s?Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1\s?Corinthians|2\s?Corinthians|Galatians|Ephesians|Philippians|Colossians|1\s?Thessalonians|2\s?Thessalonians|1\s?Timothy|2\s?Timothy|Titus|Philemon|Hebrews|James|1\s?Peter|2\s?Peter|1\s?John|2\s?John|3\s?John|Jude|Revelation)\s+(\d+)(?:\s+verse\s+(\d+))?'
    
    # bible_match = re.search(bible_ref_pattern, context, re.IGNORECASE)
    
    # if bible_match:
    #     book, chapter, verse = bible_match.groups()
    #     bible_ref = f"{book} {chapter}:{verse if verse else '1'}"
    # else:
    #     bible_ref = "No specific Bible reference found"
    
    # print(f"Found Bible Ref: {bible_ref} in context: {context[:100]}...")  # Print first 100 chars for brevity
    
    prompt = f"""1) Please answer the following [QUESTIONS] about the opened page content to the best of your ability and provided context. Be precise and helpful. Do not hallucinate and do not come up with facts you are not sure about. Avoid mentioning context as incomplete.

[QUESTIONS]: If any of the sixty six books of the bible are mentioned in the following context could you please identify it?

If any chapters or verses of the before mentioned book of the bible are mentioned could you please identify them?

If you do not identify any bible verses but recognize a quotation from the bible coud you please try to identify the bible verse reference for that quotation?

[CONTEXT]: {context}

"""

    input_ids = tokenizer.encode(prompt, return_tensors="pt")
    attention_mask = torch.ones(input_ids.shape, dtype=torch.long, device=input_ids.device)
    
    output = model.generate(
        input_ids,
        attention_mask=attention_mask,
        max_length=input_ids.shape[1] + 150,  # Increased max_length for more detailed insights
        num_return_sequences=1,
        no_repeat_ngram_size=2,
        do_sample=True,
        top_k=50,
        top_p=0.95,
        temperature=0.7,
        pad_token_id=model.config.eos_token_id
    )
    
    response = tokenizer.decode(output[0], skip_special_tokens=True)
    
    # Extract verse reference and insights
    # verse_ref_match = re.search(r"Exact Bible verse reference:\s*(.*?)\n", response)
    # insights_match = re.search(r"Key insights:(.*)", response, re.DOTALL)
    
    # verse_ref = verse_ref_match.group(1).strip() if verse_ref_match else bible_ref
    # insights = insights_match.group(1).strip() if insights_match else "No specific insights found"
    
    # Validate and correct verse reference if necessary
    # if bible_match and verse_ref != bible_ref:
    #     print(f"Warning: Model changed verse reference from {bible_ref} to {verse_ref}. Using original reference.")
    #     verse_ref = bible_ref
    
    # Clean up insights
    # insights = re.sub(r'\d+\.\d+\s*[-–]\s*', '', insights)  # Remove numbered list format
    # insights = re.sub(r'\s+', ' ', insights).strip()  # Remove extra whitespace
    
    return response

def main(video_url):
    video_id = video_url.split('v=')[-1]
    transcript = extract_transcript(video_id)
    
    if transcript:
        findings = analyze_transcript(transcript, patterns)
        
        # Sort findings by timestamp
        findings.sort(key=lambda x: x[2])
        
        print("\nFindings:")
        for finding in findings:
            text, pattern_name, timestamp, context = finding
            formatted_timestamp = format_timestamp(timestamp)
            
            # Identify verse reference and insights
            response = identify_verse_and_insights(context)
            
            print(f"[{formatted_timestamp}] ({pattern_name}) {text}:")
            print(f"Context: {context}")
            print(f"AI Response: {response}")
            # print(f"Key insights: {insights}")
            print("-" * 80)

if __name__ == "__main__":
    youtube_link = "https://www.youtube.com/watch?v=DJCHUW086cY"
    main(youtube_link)