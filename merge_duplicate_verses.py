import os
from xref_json import find_duplicate_verses, consolidate_verse_entry

def merge_duplicate_verses():
    """
    Finds and merges all duplicate verse entries across JSON files in the specified folder.
    
    Args:
        folder_path (str): Path to the folder containing verse detail JSON files
    """
    # Find all duplicates
    print("Searching for duplicate verses...")
    duplicates = find_duplicate_verses()
    
    if not duplicates:
        print("No duplicate verses found.")
        return
    
    # Print summary of duplicates found
    print(f"\nFound {len(duplicates)} duplicate verse entries:")
    for verse, locations in duplicates.items():
        print(f"\n{verse} appears in {len(locations)} files:")
        for file_path in locations:
            print(f"  - {os.path.basename(file_path)}")
    
    # Confirm before proceeding
    response = input("\nWould you like to merge these duplicates? (y/n): ")
    if response.lower() != 'y':
        print("Operation cancelled.")
        return
    
    # Process each duplicate
    print("\nMerging duplicate verses...")
    success_count = 0
    error_count = 0
    
    for verse in duplicates:
        print(f"\nProcessing {verse}...")
        try:
            if consolidate_verse_entry(verse):
                print(f"Successfully merged {verse}")
                success_count += 1
            else:
                print(f"Failed to merge {verse} - verse not found")
                error_count += 1
        except Exception as e:
            print(f"Error merging {verse}: {str(e)}")
            error_count += 1
    
    # Print summary
    print(f"\nMerge operation complete:")
    print(f"Successfully merged: {success_count}")
    print(f"Failed to merge: {error_count}")

if __name__ == "__main__":
    merge_duplicate_verses()
    