import sys
import os
sys.path.append(os.path.abspath('./bible-verse-search-app'))
from model import Evaluate

# Create an instance of the Evaluate class
evaluator = Evaluate()

# Define your input variables
text_input = "there's no good no one good no not one there is nobody righteous no"
num_responses = 10  # or any number you prefer

# Call the get_verses method
verses = evaluator.get_verses(text_input, top=num_responses)

print(verses)