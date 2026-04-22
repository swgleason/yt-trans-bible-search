import subprocess
import sys
import os
import logging_module

def change_directory(path):
    try:
        os.chdir(path)
        print(f"Successfully changed directory to: {os.getcwd()}")
    except Exception as e:
        print(f"Failed to change directory: {e}")

def process_all_channels_search():
    try:
        subprocess.run([sys.executable, 'process_all_channels_search.py'])
    except subprocess.CalledProcessError as e:
        print(f"Error process_all_channels_search.py: {e}")

def process_all_channels_recent():
    try:
        subprocess.run([sys.executable, 'process_all_channels_recent.py'])
    except subprocess.CalledProcessError as e:
        print(f"Error process_all_channels_recent.py: {e}")

# def ftp_updated_files():
#     try:
#         subprocess.run([sys.executable, 'ftp_files.py'])
#     except subprocess.CalledProcessError as e:
#         print(f"Error ftp_files.py: {e}")

if "/Users/stanleygleason/code/yt-trans-bible-search" != os.getcwd():
    change_directory("/opt/yt-trans-bible-search/")

process_all_channels_search()
process_all_channels_recent()
ftp_updated_files()
