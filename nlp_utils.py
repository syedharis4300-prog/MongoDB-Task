import re
from datetime import datetime
from collections import Counter

STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "have", "has", "are", "was", "were",
    "been", "being", "will", "would", "could", "should", "their", "there", "which", "about",
    "also", "they", "them", "what", "when", "where", "your", "you", "it's", "its", "our",
}

POSITIVE_WORDS = {"good", "growth", "gain", "positive", "strong", "bullish", "opportunity", "surge", "increase", "win", "benefit"}
NEGATIVE_WORDS = {"risk", "loss", "decline", "negative", "weak", "bearish", "drop", "fall", "crisis", "panic", "concern"}


def parse_date(value: str | None) -> datetime:
    if not value:
        return datetime.utcnow()
    try:
        if value.endswith("Z"):
            value = value.replace("Z", "+00:00")
        return datetime.fromisoformat(value)
    except ValueError:
        return datetime.utcnow()


def normalize_article(article: dict) -> dict:
    title = article.get("title") or article.get("description") or ""
    content = article.get("content") or article.get("description") or ""
    source = article.get("source", {}).get("name") if isinstance(article.get("source"), dict) else article.get("source", "unknown")
    category = article.get("category") or "general"
    return {
        "source": source or "unknown",
        "title": title.strip(),
        "url": article.get("url"),
        "published_at": parse_date(article.get("publishedAt")),
        "content": content.strip(),
        "category": category,
    }


def clean_text(text: str) -> str:
    tokens = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    return " ".join([token for token in tokens if token not in STOP_WORDS])


def extract_keywords(text: str, limit: int = 10) -> list[str]:
    normalized = clean_text(text)
    words = [word for word in normalized.split() if len(word) > 3]
    counts = Counter(words)
    return [word for word, _ in counts.most_common(limit)]


def analyze_sentiment(text: str) -> dict[str, object]:
    normalized = clean_text(text).split()
    if not normalized:
        return {"label": "neutral", "score": 0.0}

    positive_matches = sum(1 for token in normalized if token in POSITIVE_WORDS)
    negative_matches = sum(1 for token in normalized if token in NEGATIVE_WORDS)
    score = positive_matches - negative_matches
    label = "neutral"
    if score > 0:
        label = "positive"
    elif score < 0:
        label = "negative"
    return {"label": label, "score": float(score)}


def compute_relevance_score(title: str, content: str, sentiment: dict[str, object]) -> float:
    keyword_bonus = len(extract_keywords(f"{title} {content}"))
    length_score = min((len(title) + len(content)) / 200.0, 1.0)
    sentiment_weight = 1.2 if sentiment["label"] == "positive" else 0.8 if sentiment["label"] == "negative" else 1.0
    return round((keyword_bonus * 0.7 + length_score * 0.3) * sentiment_weight * 10.0, 2)


def compute_trend_score(keywords: list[str], score: float) -> float:
    base = len(keywords) * 2.5 + score * 0.1
    return round(min(max(base, 0.0), 100.0), 2)
