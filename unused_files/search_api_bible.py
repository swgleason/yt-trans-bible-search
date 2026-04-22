import requests

def search_bible_verses(query, version='de4e12af7f28f599-02', limit=10):
    api_key = "a718b7a300473a4bb5c22d9cf04a30e8"
    base_url = "https://api.scripture.api.bible/v1"
    search_endpoint = f"{base_url}/bibles/{version}/search"
    
    headers = {
        "api-key": api_key
    }
    
    params = {
        "query": query,
        "limit": limit
    }
    
    response = requests.get(search_endpoint, headers=headers, params=params)
    
    if response.status_code == 200:
        data = response.json()
        return data['data']['verses']
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

def incremental_search(full_query):
    words = full_query.split()
    
    if len(words) < 3:
        print("Query must contain at least 3 words.")
        return
    
    current_query = " ".join(words[:3])
    last_successful_query = current_query
    last_successful_results = None
    
    for i in range(3, len(words) + 1):
        results = search_bible_verses(current_query)
        
        if results:
            last_successful_query = current_query
            last_successful_results = results
            if i < len(words):
                current_query = " ".join(words[:i+1])
        else:
            break
    
    print(f"Last successful search query: '{last_successful_query}'")
    return last_successful_results

# full_search_query = "there's no good no one good no not one there is nobody righteous no"

# print(incremental_search(full_search_query))
