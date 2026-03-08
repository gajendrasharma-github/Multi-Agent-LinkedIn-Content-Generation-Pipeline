from gemini_client import call_gemini
from config import MODELS
from prompts import ALIGNER_PROMPT
from json_parser import safe_json_parse
from utils.logger import get_logger

logger = get_logger("aligner")


def aligner_agent(state):

    logger.info("Aligner started")

    raw = call_gemini(
        MODELS["aligner"],
        ALIGNER_PROMPT,
        f"""
Topics:
{state['topics']}

Select ONE best topic.

Return JSON with:
selected_topic
selected_angle
reason

Return ONLY JSON.
"""
    )

    selected = safe_json_parse(raw)

    logger.info(f"Selected topic: {selected['selected_topic']}")

    return {"selected": selected}