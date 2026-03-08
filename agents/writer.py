from gemini_client import call_gemini
from config import MODELS
from prompts import WRITER_PROMPT
from utils.logger import get_logger

logger = get_logger("writer")


def writer_agent(state):

    attempt = state.get("attempt", 0)

    topic = state["selected"]["selected_topic"]
    angle = state["selected"]["selected_angle"]

    insights = state.get("research_insights", [])
    sources = state.get("sources", [])

    logger.info(f"Writer started | attempt={attempt}")

    if attempt == 0:

        user_prompt = f"""
Write a LinkedIn post.

Topic:
{topic}

Angle:
{angle}

Key insights:
{insights}

Sources:
{sources}

Use at least one insight from the research.
Do not invent facts.
Keep the post engaging and concise.
"""

    else:

        feedback = state["critique"]["feedback"]

        user_prompt = f"""
Rewrite this LinkedIn post.

Feedback:
{feedback}

Original:
{state['post']}

Insights:
{insights}
"""

    post = call_gemini(
        MODELS["writer"],
        WRITER_PROMPT,
        user_prompt
    )

    logger.info(f"Writer response length: {len(post)}")

    return {"post": post}