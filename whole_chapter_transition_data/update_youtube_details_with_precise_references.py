import json
import os

# Function to update destination excerpts with source verses
def update_excerpts(source_excerpts, destination_data):
    # Iterate through each source excerpt
    for source_excerpt in source_excerpts:
        youtube_id = source_excerpt["youtube_id"]

        if youtube_id not in destination_data:
            continue
        
        # Extract the destination excerpts
        destination_excerpts = destination_data[youtube_id]["excerpts"]

        source_location = source_excerpt["location"]
        source_verses = set(source_excerpt["verses"])
        
        # Find the matching destination excerpt
        for dest_excerpt in destination_excerpts:
            if (dest_excerpt["location"] == source_location):
                # Replace the destination excerpt verses with the source excerpt verses
                dest_excerpt["verses"] = list(source_verses)
                break
    
        # Update the master verses array for the YouTube video
        updated_master_verses = set()
        for dest_excerpt in destination_excerpts:
            updated_master_verses.update(dest_excerpt["verses"])
    
        destination_data[youtube_id]["verses"] = list(updated_master_verses)

# Load the source excerpts
with open("replaced-whole-chapter-excerpts.json", "r") as f:
    source_excerpts = json.load(f)

# Folder containing JSON files with destination data
folder_path = "./updating_references_youtube_details"

# Process each file in the folder
for filename in os.listdir(folder_path):
    if filename.endswith(".json"):
        print(f"Processing {filename}")
        file_path = os.path.join(folder_path, filename)
        
        # Load the destination data
        with open(file_path, "r") as f:
            destination_data = json.load(f)
        
        # Update the excerpts and master verses
        update_excerpts(source_excerpts, destination_data)
        
        # Save the updated destination data back to the file
        with open(file_path, "w") as f:
            json.dump(destination_data, f, indent=4)

print("Excerpts updated successfully.")
