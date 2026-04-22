import sys
import os
sys.path.append(os.path.abspath('./bible-verse-search-app'))
from model import Evaluate
from multi_bible_search import BibleSearch

evaluator = Evaluate()
searcher = BibleSearch()

def find_common_verses(result1, result2, threshold=0.50):
    # Convert result1 to a set
    references1 = set(result1[0:25])
    
    # Create a dictionary of references and similarities from result2
    references2 = {item['reference']: item['similarity'] for item in result2 if item['similarity'] > threshold}
    
    # Find common references
    common_references = references1.intersection(references2.keys())
    
    # Create a list of tuples (reference, similarity) for common references
    common_verses_with_similarity = [(ref, references2[ref]) for ref in common_references]
    
    # Sort the list by similarity in descending order
    sorted_common_verses = sorted(common_verses_with_similarity, key=lambda x: x[1], reverse=True)
    
    # Return only the sorted references
    return [ref for ref, _ in sorted_common_verses]

def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py \"your search query\"")
        sys.exit(1)

    full_search_query = " ".join(sys.argv[1:])

    # Find common verses
    searcher_verses = searcher.search(full_search_query)
    evaluator_verses = evaluator.get_verses(full_search_query, top=100)
    common_verses = find_common_verses(searcher_verses, evaluator_verses)

    # Print the results
    if common_verses:
        print(common_verses)
    else:
        print("[]")  # Empty array if no common verses found

if __name__ == "__main__":
    main()