import asyncio
from playwright.async_api import async_playwright
import argparse

# Function to get the middle 150 characters of a query
def get_middle_150_chars(query):
    if len(query) <= 150:
        return query
    start = (len(query) - 150) // 2
    return query[start:start + 150]

# Define the main scraping function
async def main(query):
    # Get the middle 150 characters of the query
    modified_query = get_middle_150_chars(query)
    url = f"https://bibleai.com/search?q={modified_query.replace(' ', '+')}"

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url)
        await page.wait_for_selector('[data-testid="answer-list-reference"]', timeout=10000)
        await page.wait_for_selector('[data-testid="question-answer-reference"]', timeout=10000)
        
        # Extract text from the elements
        h2_elements = await page.query_selector_all('[data-testid="answer-list-reference"]')
        p_elements = await page.query_selector_all('[data-testid="question-answer-reference"]')
        
        h2_references = [await element.inner_text() for element in h2_elements]
        p_references = [await element.inner_text() for element in p_elements]

        # Combine the references into a single array
        references = list(set(h2_references + p_references))

        # Print the array of references
        if len(references):
            print(references)

        await browser.close()

# Set up command-line argument parsing
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Scrape Bible references from bibleai.com')
    parser.add_argument('query', type=str, help='Search query for bibleai.com')
    args = parser.parse_args()

    # Run the main function with the provided query
    asyncio.run(main(args.query))
