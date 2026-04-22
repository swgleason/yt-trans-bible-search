import os
import json

def compile_unique_producers(directory_path):
    producers = set()

    for filename in os.listdir(directory_path):
        if filename.endswith('.json'):
            filepath = os.path.join(directory_path, filename)
            with open(filepath, 'r', encoding='utf-8') as file:
                data = json.load(file)

            for youtube_id, details in data.items():
                producer = details.get('producer')
                if producer:
                    producers.add(producer)

    return sorted(producers)

def main():
    directory_path = "../www/data/youtube_details"
    unique_producers = compile_unique_producers(directory_path)
    
    for producer in unique_producers:
        print(producer)

if __name__ == "__main__":
    main()
