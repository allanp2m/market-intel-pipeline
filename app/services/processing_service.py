"""Silver layer — cleaning, LLM enrichment, entity extraction."""

import json
import re
from datetime import datetime, timezone
from typing import Any

from bs4 import BeautifulSoup
from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()
openai_client = AsyncOpenAI(api_key=settings.openai_api_key)

CATEGORIES = ["macro", "equities", "commodities", "crypto", "geopolitics"]


def clean_text(raw: str) -> str:
    """Remove HTML tags, normalize whitespace."""
    text = BeautifulSoup(raw, "lxml").get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


async def summarize_article(content: str) -> str:
    """Generate a concise summary using OpenAI."""
    try:
        resp = await openai_client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": "Summarize the following financial news in 2-3 sentences."},
                {"role": "user", "content": content[:4000]},
            ],
            temperature=0.3,
            max_tokens=256,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("Summarization failed: %s", exc)
        return content[:500]


async def classify_article(content: str) -> str:
    """Classify article into a financial category."""
    try:
        resp = await openai_client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Classify the following financial news into exactly one category: {', '.join(CATEGORIES)}. "
                        "Respond with only the category name, lowercase."
                    ),
                },
                {"role": "user", "content": content[:3000]},
            ],
            temperature=0.0,
            max_tokens=16,
        )
        category = resp.choices[0].message.content.strip().lower()
        return category if category in CATEGORIES else "macro"
    except Exception as exc:
        logger.error("Classification failed: %s", exc)
        return "macro"


async def extract_entities(content: str) -> dict[str, list[str]]:
    """Extract companies, tickers, and commodities from text."""
    try:
        resp = await openai_client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Extract financial entities from the text. Return valid JSON with keys: "
                        '"companies" (list), "tickers" (list), "commodities" (list). '
                        "Only include entities explicitly mentioned."
                    ),
                },
                {"role": "user", "content": content[:3000]},
            ],
            temperature=0.0,
            max_tokens=256,
        )
        return json.loads(resp.choices[0].message.content.strip())
    except Exception as exc:
        logger.error("Entity extraction failed: %s", exc)
        return {"companies": [], "tickers": [], "commodities": []}


def _parse_datetime(value: Any) -> datetime | None:
    """Parse a datetime string into a datetime object."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None


async def process_article(article: dict[str, Any]) -> dict[str, Any]:
    """Full silver-layer processing pipeline for a single article."""
    raw_content = article.get("content") or article.get("description") or ""
    cleaned = clean_text(raw_content)

    summary = await summarize_article(cleaned)
    category = await classify_article(cleaned)
    entities = await extract_entities(cleaned)

    return {
        "title": clean_text(article.get("title", "")),
        "content": cleaned,
        "source": article.get("source", {}).get("name", article.get("source", "unknown"))
        if isinstance(article.get("source"), dict)
        else article.get("source", "unknown"),
        "published_at": _parse_datetime(article.get("publishedAt")),
        "summary": summary,
        "category": category,
        "entities": entities,
        "raw_response": article,
    }
