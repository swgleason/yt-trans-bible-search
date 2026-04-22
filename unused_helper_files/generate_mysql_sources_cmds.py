import os
import json

def escape_sql(value):
    # Escape special characters for MySQL
    if isinstance(value, str):
        return value.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')
    return value

# Directory containing JSON files
json_directory = 'www/data/youtube_details'

# Iterate through JSON files in the directory
for filename in os.listdir(json_directory):
    if filename.endswith('.json'):
        file_path = os.path.join(json_directory, filename)
        
        with open(file_path, 'r') as file:
            data = json.load(file)
            
            # Assuming data is a dictionary with YouTube keys and values
            for youtube_key, youtube_value in data.items():
                # Convert the value to JSON string and escape it
                json_value = json.dumps(youtube_value)
                escaped_value = escape_sql(json_value)
                
                # Create and print MySQL command
                sql_command = f"INSERT INTO sources (id, value) VALUES ('{escape_sql(youtube_key)}', '{escaped_value}') ON DUPLICATE KEY UPDATE value = '{escaped_value}';"
                print(sql_command)

