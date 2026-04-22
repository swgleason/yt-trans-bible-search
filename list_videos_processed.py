import re
from collections import defaultdict
import glob
import os

def find_log_files(folder_path):
    """
    Find all app.log files in the specified folder.
    Returns a list of full file paths.
    """
    base_pattern = os.path.join(folder_path, "app.log*")
    return sorted(glob.glob(base_pattern))

def process_log_files(folder_path):
    date_chunks = defaultdict(list)
    date_pattern = r'^(\d{4}-\d{2}-\d{2})'
    youtube_desc_pattern = r'YOUTUBE_DESCRIPTION - (.+?)(?=\n\d{4}-\d{2}-\d{2}|\Z)'
    
    log_files = find_log_files(folder_path)
    
    if not log_files:
        print(f"No log files found in {folder_path}")
        return
    
    print(f"Found {len(log_files)} log files to process:")
    for file in log_files:
        print(f"- {file}")
    print()
    
    for log_file in log_files:
        try:
            with open(log_file, 'r', encoding='utf-8') as file:
                print(f"Processing {log_file}...")
                # Read the entire file content
                content = file.read()
                
                # Split content into chunks at timestamp boundaries
                chunks = re.split(r'(?=\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})', content)
                
                for chunk in chunks:
                    if 'YOUTUBE_DESCRIPTION' in chunk:
                        # Get the timestamp from the chunk
                        date_match = re.match(date_pattern, chunk)
                        # Look for YouTube description that might span multiple lines
                        desc_match = re.search(r'YOUTUBE_DESCRIPTION - (.*?)(?=\n\d{4}-\d{2}-\d{2}|\Z)', 
                                            chunk, re.DOTALL)
                        
                        if date_match and desc_match:
                            date = date_match.group(1)
                            description = desc_match.group(1).strip()
                            # Store file name with the description
                            date_chunks[date].append((description, log_file))
                            
        except FileNotFoundError:
            print(f"Warning: {log_file} not found, skipping...")
        except Exception as e:
            print(f"Error processing {log_file}: {str(e)}")

    # Print results
    if not date_chunks:
        print("\nNo YouTube descriptions found in any log files.")
        return
        
    for date, entries in sorted(date_chunks.items()):
        print("\n" + "="*50)
        print(f"Date: {date}")
        print("="*50 + "\n")
        
        for i, (desc, log_file) in enumerate(entries, 1):
            print(f"{i}. {os.path.basename(log_file)}: {desc}")
            
        print()
        print(f"Total Videos: {len(entries)} for {date}")
        print()

def find_specific_entry(folder_path, target_date, target_text):
    """
    Search for a specific log entry across all log files in the folder.
    """
    log_files = find_log_files(folder_path)
    
    if not log_files:
        print(f"No log files found in {folder_path}")
        return False
        
    for log_file in log_files:
        try:
            with open(log_file, 'r', encoding='utf-8') as file:
                content = file.read()
                # Split content into chunks at timestamp boundaries
                chunks = re.split(r'(?=\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})', content)
                
                for chunk_number, chunk in enumerate(chunks, 1):
                    if target_date in chunk and target_text in chunk and 'YOUTUBE_DESCRIPTION' in chunk:
                        print(f"\nFound matching entry!")
                        print(f"File: {os.path.basename(log_file)}")
                        print(f"Chunk number: {chunk_number}")
                        print(f"Content:")
                        print("-" * 50)
                        print(chunk.strip())
                        print("-" * 50)
                        return True
                        
        except FileNotFoundError:
            continue
        except Exception as e:
            print(f"Error searching {log_file}: {str(e)}")
    
    return False

if __name__ == "__main__":
    # Specify the folder path where log files are located
    folder_path = "."  # Current directory - change this to your log files folder path
    
    # Search for specific entry
    target_date = "2024-10-24"
    target_text = "Keep Yourselves From Idols"
    print("Searching for specific entry...")
    if not find_specific_entry(folder_path, target_date, target_text):
        print("\nSpecific entry not found in any log file.")
    
    # Process all log files
    print("\nProcessing all YouTube descriptions from log files...")
    process_log_files(folder_path)



# import re
# from collections import defaultdict
# import glob
# import os

# def find_log_files(folder_path):
#     """
#     Find all app.log files in the specified folder.
#     Returns a list of full file paths.
#     """
#     # Pattern to match app.log and app.log.{number}
#     base_pattern = os.path.join(folder_path, "app.log*")
#     return sorted(glob.glob(base_pattern))

# def process_log_files(folder_path):
#     date_chunks = defaultdict(list)
#     date_pattern = r'^(\d{4}-\d{2}-\d{2})'
#     youtube_desc_pattern = r'YOUTUBE_DESCRIPTION - (.+)$'
    
#     # Get all log files from the folder
#     log_files = find_log_files(folder_path)
    
#     if not log_files:
#         print(f"No log files found in {folder_path}")
#         return
    
#     print(f"Found {len(log_files)} log files to process:")
#     for file in log_files:
#         print(f"- {file}")
#     print()
    
#     for log_file in log_files:
#         try:
#             with open(log_file, 'r', encoding='utf-8') as file:
#                 print(f"Processing {log_file}...")
#                 for line in file:
#                     if 'YOUTUBE_DESCRIPTION' in line:
#                         date_match = re.match(date_pattern, line)
#                         desc_match = re.search(youtube_desc_pattern, line)
#                         if date_match and desc_match:
#                             date = date_match.group(1)
#                             description = desc_match.group(1)
#                             # Store file name with the description
#                             date_chunks[date].append((description, log_file))
#                 print(date_chunks)
#         except FileNotFoundError:
#             print(f"Warning: {log_file} not found, skipping...")
#         except Exception as e:
#             print(f"Error processing {log_file}: {str(e)}")

#     # Print results
#     if not date_chunks:
#         print("\nNo YouTube descriptions found in any log files.")
#         return
        
#     for date, entries in sorted(date_chunks.items()):
#         print("\n" + "="*50)
#         print(f"Date: {date}")
#         print("="*50 + "\n")
        
#         for i, (desc, log_file) in enumerate(entries, 1):
#             print(f"{i}. {os.path.basename(log_file)}: {desc}")
        
#         print()
#         print(f"Total Videos: {len(entries)} for {date}")
#         print()

# def find_specific_entry(folder_path, target_date, target_text):
#     """
#     Search for a specific log entry across all log files in the folder.
#     """
#     log_files = find_log_files(folder_path)
    
#     if not log_files:
#         print(f"No log files found in {folder_path}")
#         return False
        
#     for log_file in log_files:
#         try:
#             with open(log_file, 'r', encoding='utf-8') as file:
#                 for line_number, line in enumerate(file, 1):
#                     if target_date in line and target_text in line:
#                         print(f"\nFound matching entry!")
#                         print(f"File: {os.path.basename(log_file)}")
#                         print(f"Line number: {line_number}")
#                         print(f"Content: {line.strip()}")
#                         return True
#         except FileNotFoundError:
#             continue
#         except Exception as e:
#             print(f"Error searching {log_file}: {str(e)}")
    
#     return False

# if __name__ == "__main__":
#     # Specify the folder path where log files are located
#     folder_path = "."  # Current directory - change this to your log files folder path
    
#     # Search for specific entry
#     # target_date = "2024-10-24"
#     # target_text = "Keep Yourselves From Idols"
#     # print("Searching for specific entry...")
#     # if not find_specific_entry(folder_path, target_date, target_text):
#     #     print("\nSpecific entry not found in any log file.")
    
#     # Process all log files
#     print("\nProcessing all YouTube descriptions from log files...")
#     process_log_files(folder_path)


