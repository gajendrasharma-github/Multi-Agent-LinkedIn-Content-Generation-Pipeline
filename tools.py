import requests
import time
import threading
from bs4 import BeautifulSoup
from utils.logger import get_logger
from config import TAVILY_API_KEY, EXA_API_KEY, FIRECRAWL_API_KEY, NEWS_API_KEY

logger = get_logger("tools")

TIMEOUT = 15
MAX_RETRIES = 3

# simple in-memory cache
CACHE = {}

# firecrawl rate limiter
LAST_FIRECRAWL_CALL = 0
FIRECRAWL_DELAY = 2
_firecrawl_lock = threading.Lock()


def request_with_retry(method, url, **kwargs):

    for attempt in range(MAX_RETRIES):

        try:

            res = requests.request(method, url, **kwargs)
            res.raise_for_status()

            return res

        except Exception as e:

            logger.warning(f"Request failed: {e}")

            if attempt == MAX_RETRIES - 1:
                raise

            time.sleep(2)


def tavily_search(query):

    if query in CACHE:
        logger.info("Tavily cache hit")
        return CACHE[query]

    logger.info(f"Tavily search | query='{query}'")

    url = "https://api.tavily.com/search"

    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "max_results": 5
    }

    res = request_with_retry("POST", url, json=payload, timeout=TIMEOUT)

    results = res.json().get("results", [])

    for r in results:
        logger.info(f"Tavily URL: {r.get('url')}")

    CACHE[query] = results

    return results


def exa_search(query):

    logger.info(f"Exa search | query='{query}'")

    url = "https://api.exa.ai/search"

    headers = {"x-api-key": EXA_API_KEY}

    payload = {
        "query": query,
        "numResults": 5
    }

    res = request_with_retry(
        "POST",
        url,
        json=payload,
        headers=headers,
        timeout=TIMEOUT
    )

    results = res.json().get("results", [])

    for r in results:
        logger.info(f"Exa URL: {r.get('url')}")

    return results


def fallback_extract(url):

    try:

        res = requests.get(url, timeout=TIMEOUT)

        soup = BeautifulSoup(res.text, "html.parser")

        text = soup.get_text(separator=" ", strip=True)

        logger.info("Fallback scraper used")

        return text[:5000]

    except Exception as e:

        logger.warning(f"Fallback scraping failed: {e}")

        return ""


def firecrawl_extract(url):

    global LAST_FIRECRAWL_CALL

    if "youtube.com" in url or "youtu.be" in url:
        logger.info(f"Skipping non-article URL: {url}")
        return ""

    logger.info(f"Scraping: {url}")

    # thread-safe rate limiter
    with _firecrawl_lock:
        now = time.time()
        elapsed = now - LAST_FIRECRAWL_CALL

        if elapsed < FIRECRAWL_DELAY:
            time.sleep(FIRECRAWL_DELAY - elapsed)

        LAST_FIRECRAWL_CALL = time.time()

    endpoint = "https://api.firecrawl.dev/v1/scrape"

    headers = {
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}"
    }

    payload = {
        "url": url,
        "formats": ["markdown"]
    }

    try:

        res = request_with_retry(
            "POST",
            endpoint,
            json=payload,
            headers=headers,
            timeout=TIMEOUT
        )

        data = res.json()

        content = data.get("data", {}).get("markdown", "")

        logger.info(f"Firecrawl extracted {len(content)} characters")

        if not content:

            logger.warning("Firecrawl returned empty. Using fallback.")

            content = fallback_extract(url)

        if content:
            logger.info(f"Preview: {content[:300]}")

        return content

    except Exception as e:

        logger.error(f"Firecrawl error: {e}")

        return fallback_extract(url)


def news_search(query):

    logger.info(f"News search | query='{query}'")

    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}&pageSize=5"

    res = request_with_retry("GET", url, timeout=TIMEOUT)

    articles = res.json().get("articles", [])

    for a in articles:
        logger.info(f"News: {a['title']}")

    return articles