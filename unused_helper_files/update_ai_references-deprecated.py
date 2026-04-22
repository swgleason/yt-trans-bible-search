import json
import pythonbible as bible

def process_json_files(input_file_path, output_file_path):
    # Read the input JSON file
    with open(input_file_path, 'r') as input_file:
        input_data = json.load(input_file)
    
    # Read the output JSON file
    with open(output_file_path, 'r') as output_file:
        output_data = json.load(output_file)
    
    # Iterate over each key in the input JSON data
    for video_id, content in input_data.items():
        # Extract the summary
        summary = content.get('summary', '')
        
        # Get references from the summary
        references = bible.get_references(summary)
        # print(references)
        
        # Format the references
        formatted_references = bible.format_scripture_references(references)
        # print(formatted_references)
        
        # Ensure the video_id exists in the output data
        if video_id in output_data:
            # Add the formatted references to the output data under "ai_verses"
            output_data[video_id]['ai_verses'] = formatted_references
    
    # Write the updated output JSON back to the file
    with open(output_file_path, 'w') as output_file:
        json.dump(output_data, output_file)

# Example usage
input_file_path = 'www/summaries/ai_summaries.json'
output_file_path = 'www/data/youtube_details.json'
process_json_files(input_file_path, output_file_path)
