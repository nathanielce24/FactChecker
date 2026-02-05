"""Trusted sources and URL utilities."""
import os
import json


def load_trusted_sources() -> list:
    sources_path = os.path.join(os.path.dirname(__file__), '..', 'prompts', 'trusted_sources.json')
    with open(sources_path, 'r') as f:
        data = json.load(f)
    return data.get('trusted_sources', [])


def sort_urls_by_trusted_sources(urls: list) -> list:
    trusted_sources = load_trusted_sources()
    sorted_urls = []
    remaining_urls = urls.copy()
    
    # Add trusted sources in order they appear in the JSON file
    for source in trusted_sources:
        for url in remaining_urls[:]:
            if source in url:
                sorted_urls.append(url)
                remaining_urls.remove(url)
                break
    
    # Add remaining URLs
    sorted_urls.extend(remaining_urls)
    return sorted_urls
