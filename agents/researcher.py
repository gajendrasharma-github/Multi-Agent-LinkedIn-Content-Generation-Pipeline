from concurrent.futures import ThreadPoolExecutor
from utils.logger import get_logger
from tools import tavily_search, exa_search, firecrawl_extract
from json_parser import safe_json_parse
from gemini_client import call_gemini
from config import MODELS
from prompts import RESEARCHER_PROMPT

logger = get_logger("researcher")

MAX_RESEARCH_CHARS = 4000


def researcher_agent(state):

    theme = state["theme"]

    logger.info(f"Research started | theme='{theme}'")

    tavily_results = tavily_search(theme)
    exa_results = exa_search(theme)

    urls = [r["url"] for r in tavily_results] + [r["url"] for r in exa_results]

    urls = list(dict.fromkeys(urls))[:5]

    logger.info(f"Selected URLs: {urls}")

    documents = []

    def scrape(url):

        content = firecrawl_extract(url)

        if len(content) > 500:
            return content[:1500]

        return None

    with ThreadPoolExecutor(max_workers=5) as executor:

        results = list(executor.map(scrape, urls))

    for r in results:
        if r:
            documents.append(r)

    research_material = "\n\n".join(documents)[:MAX_RESEARCH_CHARS]

    logger.info(f"Compressed research corpus: {len(research_material)} chars")

    insight_prompt = f"""
Extract 5 factual insights from the research.

Each insight should be concise and practical.

Return JSON list.

Research:
{research_material}
"""

    insights_raw = call_gemini(
        MODELS["researcher"],
        RESEARCHER_PROMPT,
        insight_prompt
    )

    insights = safe_json_parse(insights_raw)

    logger.info(f"Extracted insights: {insights}")

    topic_prompt = f"""
Using these insights generate 5 strong LinkedIn post topics.

Insights:
{insights}

Return JSON.
"""

    topics_raw = call_gemini(
        MODELS["researcher"],
        RESEARCHER_PROMPT,
        topic_prompt
    )

    topics = safe_json_parse(topics_raw)

    return {
        "topics": topics,
        "research_material": research_material,
        "research_insights": insights,
        "sources": urls
    }