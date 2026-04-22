import sys
import os
sys.path.append(os.path.abspath('./bible_verse_search_app'))
from model import Evaluate

evaluator = Evaluate()
text="never challenge your sovereignty and i'll never question your plan for my life are you ready to dive into the scriptures tonight today's been bible study today we had a bible study on the book of jude today we're going to talk about that greatest pathway that leads to blessing proverbs chapter 29 verse 23 i apologize over my voice hopefully you'll get stronger as we go proverbs 29 and 23 a man's pride will bring him low but honor shall uphold the humble in spirit pride will always ruin your life it will ruin your relationships it really uh makes you lose in"
evaluator_verses = evaluator.get_verses(text, top=1000)
print(evaluator_verses)
