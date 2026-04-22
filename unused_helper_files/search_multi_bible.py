from multi_bible_search import BibleSearch

searcher = BibleSearch()
query_results = searcher.search("he said be ye holy as I")
print(query_results[0:10])