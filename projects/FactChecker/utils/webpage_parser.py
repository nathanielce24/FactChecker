import requests
import time
import random
import warnings
from bs4 import BeautifulSoup
from newspaper import Article, Config
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import urllib3

# Suppress SSL and other urllib3 warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings('ignore')


def get_common_headers():
    """Get headers that simulate a real browser request."""
    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "deflate",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Referer": "https://www.google.com/",
    }


def get_requests_session():
    """Create a requests session with retry logic and proper configuration."""
    session = requests.Session()
    
    # Configure retries with exponential backoff
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session


def get_newspaper_config():
    config = Config()
    config.browser_user_agent = get_common_headers()["User-Agent"]
    config.request_timeout = 15
    # Add headers to newspaper config
    config.headers = get_common_headers()
    return config


def extract_with_newspaper(url):
    try:
        article = Article(url, config=get_newspaper_config())
        article.download()
        # Clean the HTML before parsing to remove control characters
        article.html = ''.join(char for char in article.html if ord(char) >= 32 or char in '\n\t\r')
        article.parse()

        if not article.text:
            raise ValueError("No article text extracted by newspaper")

        return article.title, article.text
    except Exception as e:
        raise e


def extract_with_beautifulsoup(url):
    session = get_requests_session()
    headers = get_common_headers()
    
    try:
        # Add random delay to avoid being blocked
        time.sleep(random.uniform(0.5, 2.0))
        
        response = session.get(
            url, 
            headers=headers, 
            timeout=15,
            verify=False,  # Disable SSL verification for problematic sites
            allow_redirects=True
        )
        response.raise_for_status()

        # Handle encoding properly - replace problematic characters
        text_content = response.text
        # Remove control characters and null bytes
        text_content = ''.join(char for char in text_content if ord(char) >= 32 or char in '\n\t\r')
        
        soup = BeautifulSoup(text_content, "html.parser")

        title_tag = soup.find("h1")
        paragraphs = soup.select("div[data-testid='paragraph']")

        title = title_tag.get_text(strip=True) if title_tag else ""
        text = "\n\n".join(p.get_text(strip=True) for p in paragraphs)

        if not text:
            raise ValueError("No article text extracted by BeautifulSoup")

        return title, text
    except Exception as e:
        raise e
    finally:
        session.close()


def get_webpage_text(url):
    try:
        title, text = extract_with_newspaper(url)
    except Exception as e:
        try:
            title, text = extract_with_beautifulsoup(url)
        except requests.exceptions.HTTPError as http_error:
            # Log HTTP errors but don't print for 404s and 403s
            if http_error.response.status_code in [403, 404]:
                return None
            print(
                f"HTTP error extracting article from {url}: {http_error}"
            )
            return None
        except Exception as fallback_error:
            print(
                f"Error extracting article from {url}\n"
                f"newspaper3k error: {e}\n"
                f"BeautifulSoup error: {fallback_error}"
            )
            return None

    return f"Title: {title}\n\n{text}"
