import pythonbible as bible

summary = "haste and in their enthusiasm the people of bmesh they made three fatal errors number one they offered cows female when the law of god in leviticus 1:3 said sacrifice bulls male animals secondly they they put the ark on a large rock for everybody to see and celebrate but numbers 4:5 tells us that every time the ark moves out of the tabernacle it's to be covered up nobody's supposed to look on it but third most insane of all the bible says they looked inside the ark and because they didn't take their own god seriously 50,000 70"

# Get references from the summary
references = bible.get_references(summary)

# Format the references
formatted_references = bible.format_scripture_references(references)
print(formatted_references) # Output: Leviticus 1:3;Numbers 4:5