import json
import re


def safe_json_parse(text: str):
    """
    Extract and parse the first valid JSON object or array from LLM output.
    Handles cases where LLM adds explanations before/after JSON.
    """

    if not text:
        raise ValueError("Empty response from LLM")

    text = text.strip()

    # First try direct parsing
    try:
        return json.loads(text)
    except Exception:
        pass

    # Remove markdown fences if present
    text = re.sub(r"```json|```", "", text).strip()

    # Find JSON array or object (greedy to capture outermost structure)
    match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)

    if not match:
        raise ValueError(f"No JSON found in LLM response:\n{text}")

    json_str = match.group(1)

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        # Last attempt: remove trailing commas
        json_str = re.sub(r",(\s*[}\]])", r"\1", json_str)
        return json.loads(json_str)