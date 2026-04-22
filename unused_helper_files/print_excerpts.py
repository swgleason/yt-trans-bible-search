import json

# Define the JSON file path
json_file_path = 'youtube_details.json'

def print_youtube_details(youtube_id):
    try:
        # Read the existing JSON data
        with open(json_file_path, 'r') as file:
            youtube_details = json.load(file)
    except FileNotFoundError:
        # If the file does not exist, create an empty dictionary
        youtube_details = {}

    if youtube_id not in youtube_details:
        print(f"No detials for {youtube_id}")
        return

    data = youtube_details[youtube_id]
    
    # Print the title and producer
    print(f"({data['title']}) title: {data['title']}")
    print(f"({data['title']}) producer: {data['producer']}")

    # Print each excerpt
    for excerpt in data['excerpts']:
        pattern_name = excerpt['pattern_name']
        print(f"[{excerpt['location']}] ({pattern_name}) {excerpt['transcript']}")
        print()

# Example usage
youtube_id = "hV0qObmSwo4"
print_youtube_details(youtube_id)
