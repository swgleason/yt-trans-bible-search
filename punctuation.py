import subprocess

def add_punctuation_with_apple(text):
    """
    Uses macOS's AppleScript to call the Intelligence Proofread tool to add punctuation.
    """
    # AppleScript to use the proofreading tool (hypothetical, as actual script might differ)
    applescript = f'''
    set originalText to "{text}"
    set punctuatedText to do shell script "osascript -e 'tell application \\"System Events\\" to keystroke \\"{text}\\" using {command down, shift down}'"
    return punctuatedText
    '''
    try:
        # Run the AppleScript and get the result
        result = subprocess.check_output(['osascript', '-e', applescript], text=True)
        return result.strip()
    except subprocess.CalledProcessError as e:
        print("Error occurred while adding punctuation:", e)
        return None

# Example usage
transcript_excerpt = "this is a sample youtube transcript that needs punctuation"
punctuated_text = add_punctuation_with_apple(transcript_excerpt)
print("Punctuated Text:", punctuated_text)




# from transformers import AutoTokenizer, AutoModelForTokenClassification, pipeline

# # Load the pre-trained model and tokenizer
# tokenizer = AutoTokenizer.from_pretrained("oliverguhr/fullstop-punctuation-multilang-large")
# model = AutoModelForTokenClassification.from_pretrained("oliverguhr/fullstop-punctuation-multilang-large")

# # Set up the punctuation restoration pipeline
# punctuator = pipeline("ner", model=model, tokenizer=tokenizer, aggregation_strategy="simple")

# def restore_punctuation_and_capitalize(text):
#     # Use the pipeline to get punctuation predictions
#     result = punctuator(text)
    
#     # Initialize empty string for constructing punctuated text
#     punctuated_text = ""
#     last_end = 0
#     capitalize_next = True  # Flag to capitalize the start of each sentence
    
#     for item in result:
#         start, end = item["start"], item["end"]
        
#         # Append text between the last end and the current start to maintain spaces
#         if last_end < start:
#             punctuated_text += text[last_end:start]
        
#         # If starting a new sentence, capitalize the first word
#         word = item["word"].capitalize() if capitalize_next else item["word"]
#         punctuated_text += word

#         # Apply the predicted punctuation based on the label
#         label = item["entity_group"]
#         if label == ".":
#             punctuated_text += ". "
#             capitalize_next = True  # Set flag to capitalize next word
#         elif label == ",":
#             punctuated_text += ", "
#             capitalize_next = False
#         elif label == "?":
#             punctuated_text += "? "
#             capitalize_next = True
#         elif label == "!":
#             punctuated_text += "! "
#             capitalize_next = True
#         elif label == ":":
#             punctuated_text += ": "
#             capitalize_next = False
#         else:
#             punctuated_text += " "
#             capitalize_next = False
        
#         last_end = end

#     # Append any remaining text after the last punctuation
#     punctuated_text += text[last_end:]
#     return punctuated_text.strip()

# # Example usage
# transcript_excerpt = "said i pray thee was not this my saying when i said in my country therefore i fled before other tausha's here it is for i knew that thou art a gracious god and a merciful slow to anger god and a great kindness and repentant thee of the evil jonah's knowledge of the greatness and goodness of god he's what caused him not to go to nineveh you know our plain english he would simply say i knew you'd do that i knew you would if i preached impending judgment if i preached the wrath of god to come"
# punctuated_text = restore_punctuation_and_capitalize(transcript_excerpt)
# print("Original:", transcript_excerpt)
# print("Punctuated:", punctuated_text)
