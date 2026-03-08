# LinkedIn Content Creator
### Multi-Agent Pipeline · LangGraph + Gemini

---

## Project Structure

```
├── .env                  # API keys (you fill this in)
├── config.py             # Model names and API key loading
├── state.py              # LangGraph TypedDict state schema
├── pipeline.py           # Graph definition and routing logic
├── main.py               # Entry point
├── prompts.py            # All system prompts + brand context
├── gemini_client.py      # Gemini API wrapper with retry
├── json_parser.py        # Robust JSON extractor for LLM output
├── tools.py              # Tavily, Exa, Firecrawl search/scrape tools
├── requirements.txt
├── agents/
│   ├── researcher.py     # Searches web, extracts insights, generates topics
│   ├── aligner.py        # Picks the best topic for the brand
│   ├── writer.py         # Drafts post in brand voice
│   └── critic.py         # Scores post and approves or requests rewrite
└── utils/
    └── logger.py         # Structured logging to console + file
```

## Agent Pipeline

```
START
  │
  ▼
[Researcher]  →  Searches Tavily + Exa, scrapes URLs, extracts 5 insights, generates 5 topics
  │
  ▼
[Aligner]     →  Picks the 1 best topic for the brand
  │
  ▼
[Writer]      →  Drafts post in brand voice
  │
  ▼
[Critic]      →  Scores post (1-10 across 5 dimensions)
  │
  ├── APPROVED (score ≥ 7.5)  →  END
  │
  └── REWRITE  (up to 3x)     →  back to [Writer]
```

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your API keys
Create a `.env` file in the project root:
```
GEMINI_API_KEY=your_gemini_key
TAVILY_API_KEY=your_tavily_key
EXA_API_KEY=your_exa_key
FIRECRAWL_API_KEY=your_firecrawl_key
```

Get your keys at:
- Gemini: https://aistudio.google.com/app/apikey
- Tavily: https://tavily.com
- Exa: https://exa.ai
- Firecrawl: https://firecrawl.dev

### 3. Run the pipeline
```bash
python main.py
```

---

## How It Works

1. Set a broad theme in `main.py` (e.g. `"Agentic AI"`, `"LangGraph"`, `"RAG systems"`)
2. The pipeline runs 4 agents in sequence
3. The final approved post is printed to the console
4. All agent activity is logged to `logs/pipeline.log`

---

## Customizing the Brand Voice

Edit `prompts.py` → update `BRAND_CONTEXT` with your own post examples and voice rules.
