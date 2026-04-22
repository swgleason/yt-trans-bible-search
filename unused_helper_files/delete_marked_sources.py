import json
import subprocess

def main(json_file, script_to_call):
    # Read the JSON file
    with open(json_file, 'r') as file:
        data = json.load(file)
    
    # Iterate over each item in the JSON file
    for item in data:
        verse = item['verse']
        source = item['source']
        
        # Call the other Python script with verse and source as arguments
        subprocess.run(['python', script_to_call, verse, source])

    # Reset the JSON file to an empty array
    with open(json_file, 'w') as file:
        json.dump([], file)

if __name__ == '__main__':
    json_file = "www/data/sources_marked_for_deletion.json"
    script_to_call = "delete_scripture_sources.py"
    main(json_file, script_to_call)
