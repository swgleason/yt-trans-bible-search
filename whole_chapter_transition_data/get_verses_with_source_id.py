import json

def filter_json_by_source_id(input_file, source_id, output_file):
    # Load the JSON data from the input file
    with open(input_file, 'r') as f:
        data = json.load(f)

    # Create a dictionary to hold the filtered data
    filtered_data = {}

    # Iterate over each verse in the JSON data
    for key, value in data.items():
        # Check if the source id is present in the sources array
        if any(source.get('id') == source_id for source in value.get('sources', [])):
            # If found, add the verse to the filtered data
            filtered_data[key] = value

    # Write the filtered data to the output file
    with open(output_file, 'w') as f:
        json.dump(filtered_data, f, indent=4)

# Example usage
input_file = '../scripture_connections.json'  # Replace with your input JSON file path
source_id = 't7TkbSuW7Gs'  # Replace with the source ID you're looking for
output_file = 'tmp_scriptures.json'  # Replace with your desired output file path

filter_json_by_source_id(input_file, source_id, output_file)
