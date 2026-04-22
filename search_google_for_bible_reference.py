import requests
from bs4 import BeautifulSoup
import pythonbible as bible
from collections import Counter
import sys

def search_google(query):
    # Perform a Google search with the given query
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
    }
    response = requests.get(f"https://www.google.com/search?q={query}", headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    results = soup.find_all("div", class_="BNeawe s3v9rd AP7Wnd")
    
    # Extract the text content from the search results
    search_results_text = [result.get_text() for result in results]
    return search_results_text

def extract_verse_references(search_results):
    # Extract possible Bible verse references from the search results
    all_references = []
    for text in search_results:
        references = bible.get_references(text)
        formatted_references = bible.format_scripture_references(references)
        if formatted_references:
            all_references.extend(formatted_references.split("; "))
    return all_references

def find_most_popular_reference(references):
    # Find the most popular (frequently appearing) reference
    reference_count = Counter(references)
    most_common_reference, _ = reference_count.most_common(1)[0]
    return most_common_reference

def main():
    # Check if the correct number of arguments is provided
    if len(sys.argv) != 2:
        print("Usage: python script_name.py 'query'")
        print("Example: python script_name.py 'repent and be baptized'")
        sys.exit(1)

    # Get the Bible verse from command line argument
    query = sys.argv[1]

    search_results = search_google(query)
    references = extract_verse_references(search_results)
    if references:
        most_popular_reference = find_most_popular_reference(references)
        print(most_popular_reference)
    else:
        print("No references found.")

if __name__ == "__main__":
    main()
