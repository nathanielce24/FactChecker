"""Client modules for external services.

This package provides clients for:
- Gemini: Google's Gemini API for NLP tasks
- Search: Brave Search API for web searches
- MiniCheck: MiniCheck model for fact-checking claims against documents
"""

from .gemini_client import GeminiClient
from .search_client import get_top_results, get_result_urls
from .minicheck_client import MiniCheckClient, get_minicheck_client

__all__ = [
    'GeminiClient',
    'get_top_results',
    'get_result_urls',
    'MiniCheckClient',
    'get_minicheck_client',
]
