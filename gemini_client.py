import time
from utils.logger import get_logger
from google import genai
from config import GEMINI_API_KEY

logger = get_logger("gemini")

client = genai.Client(api_key=GEMINI_API_KEY)

MAX_RETRIES = 3


def call_gemini(model_name, system_prompt, user_prompt):

    for attempt in range(MAX_RETRIES):

        try:

            start = time.time()

            response = client.models.generate_content(
                model=model_name,
                contents=f"{system_prompt}\n\n{user_prompt}"
            )

            text = response.text.strip()

            latency = round(time.time() - start, 2)

            logger.info(f"Model={model_name} latency={latency}s")

            return text

        except Exception as e:

            logger.warning(f"Gemini call failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")

            if attempt == MAX_RETRIES - 1:
                raise

            time.sleep(2 ** attempt)
