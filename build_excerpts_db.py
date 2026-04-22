import json
import sqlite3
import os
import glob
from datetime import datetime

# Paths
YT_DETAILS_DIR = 'www/data/youtube_details'
DB_PATH = 'www/data/excerpts.sqlite'

def build_db():
    print(f"Building SQLite database at {DB_PATH}...")
    
    # Remove old DB if exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create table
    cursor.execute('''
        CREATE TABLE excerpts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            verse TEXT,
            youtube_id TEXT,
            youtube_title TEXT,
            youtube_channel TEXT,
            youtube_publish_date TEXT,
            timestamp_ms INTEGER,
            location TEXT,
            transcript TEXT
        )
    ''')
    
    # Create indices
    cursor.execute('CREATE INDEX idx_verse ON excerpts(verse)')
    cursor.execute('CREATE INDEX idx_publish_date ON excerpts(youtube_publish_date DESC)')
    
    # Read files and insert data
    files = glob.glob(os.path.join(YT_DETAILS_DIR, '*.json'))
    total_files = len(files)
    count = 0
    row_count = 0
    
    for file_path in files:
        count += 1
        print(f"Processing file {count}/{total_files}: {os.path.basename(file_path)}")
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            for yt_id, details in data.items():
                title = details.get('title', '')
                producer = details.get('producer', '')
                publish_date = details.get('publish_date', '')
                
                excerpts = details.get('excerpts', [])
                for excerpt in excerpts:
                    location = excerpt.get('location', '')
                    transcript = excerpt.get('transcript', '')
                    verses = excerpt.get('verses', [])
                    
                    for verse in verses:
                        cursor.execute('''
                            INSERT INTO excerpts (
                                verse, youtube_id, youtube_title, youtube_channel, 
                                youtube_publish_date, location, transcript
                            ) VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (verse, yt_id, title, producer, publish_date, location, transcript))
                        row_count += 1
                        
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    conn.commit()
    conn.close()
    print(f"Database built successfully. Inserted {row_count} excerpt records across {count} files.")

if __name__ == '__main__':
    build_db()
