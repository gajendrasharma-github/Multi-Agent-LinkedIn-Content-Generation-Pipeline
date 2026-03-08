import json
from gemini_client import call_gemini
from config import MODELS
from prompts import CRITIC_PROMPT
from json_parser import safe_json_parse



def critic_agent(state):

    raw = call_gemini(
        MODELS["critic"],
        CRITIC_PROMPT,
        f"Review this LinkedIn post:\n\n{state['post']}"
    )

    critique = safe_json_parse(raw)

    updates = {
        "critique": critique,
        "attempt": state.get("attempt", 0) + 1
    }

    if critique["verdict"] == "APPROVED":
        updates["final_post"] = state["post"]

    return updates