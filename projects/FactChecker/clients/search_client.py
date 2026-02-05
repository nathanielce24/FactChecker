import requests
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BRAVE_API_KEY")
BASE_URL = "https://api.search.brave.com/res/v1/web/search"
HEADERS = {
    "Accept": "application/json",
    "X-Subscription-Token": API_KEY
}

def get_top_results(query: str, num_results: int = 1):
    if not API_KEY:
        raise ValueError("API key not provided")

    params = {"q": query}
    response = requests.get(BASE_URL, headers=HEADERS, params=params)
    response.raise_for_status()  # Raise an exception if the request fails
    
    # Ensure proper encoding and decode the response content
    response.encoding = 'utf-8'
    results = response.json()
    web_results = results.get("web", {}).get("results", [])

    top_results = web_results[:num_results]
    formatted_results = [
        {
            "title": result.get("title"),
            "url": result.get("url", "").strip() if result.get("url") else "",
            "description": result.get("description")
        }
        for result in top_results
    ]
    return formatted_results

def get_result_urls(query: str, num_results: int = 15):
    results = get_top_results(query, num_results)
    # Filter out empty URLs and ensure they're properly cleaned
    return [url.strip() for url in [result["url"] for result in results] if url.strip()]