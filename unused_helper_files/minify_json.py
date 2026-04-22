import os
import json

def minify_json_files_in_folder(folder_path):
    # Iterate over all files in the folder
    for filename in os.listdir(folder_path):
        if filename.endswith('.json'):  # Process only JSON files
            file_path = os.path.join(folder_path, filename)
            
            # Open the file and load its content
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            # Minify the JSON by dumping it with no spaces
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, separators=(',', ':'))
            
            print(f"Minified: {filename}")

# Example usage:
folder_path = '../updating_references_youtube_details'
minify_json_files_in_folder(folder_path)
