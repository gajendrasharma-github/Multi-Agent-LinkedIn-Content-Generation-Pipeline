import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
EXA_API_KEY = os.getenv("EXA_API_KEY")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

MODELS = {
    "researcher": "models/gemini-3-pro-preview",
    "aligner": "models/gemini-3.1-pro-preview",
    "writer": "models/gemini-3.1-pro-preview",
    "critic": "models/gemini-3.1-flash-lite-preview"
}