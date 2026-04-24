# AI-Powered Market Intelligence & Trend Analytics Platform

## Overview
This backend project provides a production-ready system for ingesting news from the News API, processing it into structured market intelligence, storing both raw and enriched records in MongoDB, and exposing analytics through FastAPI.

Core features:
- News ingestion from News API
- Raw and processed MongoDB storage
- Keyword extraction and sentiment classification
- Trend detection, search, and analytics endpoints
- Background ingestion processing
- In-memory/Redis caching for analytics
- Clean, modular service-based architecture

## Architecture

```
[Client] --> [FastAPI API Layer] --> [Service Layer]
                                       |--> [NewsAPI ingestion]
                                       |--> [Data processing]
                                       |--> [MongoDB raw_data]
                                       |--> [MongoDB processed_data]
                                       |--> [Cache layer (Redis/in-memory)]
```

## Folder Structure

- `app/main.py` — FastAPI app and startup logic
- `app/api/endpoints.py` — REST endpoint definitions
- `app/services/news_service.py` — News API ingestion logic
- `app/services/processing_service.py` — NLP processing and analytics
- `app/database/client.py` — MongoDB connection and index creation
- `app/utils/` — environment, logging, caching, NLP helpers
- `app/schemas/` — request and response models
- `app/models/` — raw/processed document shapes

## Installation

1. Create a virtual environment
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env`
   ```bash
   copy .env.example .env
   ```
4. Populate `NEWS_API_KEY`, `MONGODB_URI`, and optional `REDIS_URL`

## Environment Variables

- `NEWS_API_KEY` — News API key
- `MONGODB_URI` — MongoDB Atlas connection string
- `MONGODB_DB` — database name (default: `market_intelligence`)
- `REDIS_URL` — optional cache backend
- `DEFAULT_NEWS_QUERY` — default ingest query
- `INGEST_PAGE_SIZE` — number of articles per ingest

## MongoDB Schema Examples

### `raw_data`
```json
{
  "source": "Reuters",
  "title": "Market trends today",
  "url": "https://...",
  "published_at": "2026-04-24T12:30:00Z",
  "content": "Full article content...",
  "category": "general",
  "ingested_at": "2026-04-24T12:31:00Z",
  "raw_payload": { ... },
  "processed": false
}
```

### `processed_data`
```json
{
  "raw_id": "ObjectId(...)",
  "source": "Reuters",
  "title": "Market trends today",
  "url": "https://...",
  "published_at": "2026-04-24T12:30:00Z",
  "content": "Full article content...",
  "category": "general",
  "keywords": ["market", "trends", "investment"],
  "sentiment": "positive",
  "sentiment_score": 2.0,
  "score": 12.4,
  "trend_score": 18.4,
  "updated_at": "2026-04-24T12:31:10Z"
}
```

### Indexing strategy
- `raw_data`: `published_at`, `source`, `url`
- `processed_data`: `published_at`, `sentiment`, `score`, full-text index on `keywords`, `title`, `content`

## API Endpoints

Base URL: `/api`

### POST `/api/ingest`
Start an ingestion job for News API data.

Request body:
```json
{
  "query": "market intelligence",
  "page_size": 20
}
```

Response:
```json
{
  "status": "queued",
  "message": "Ingestion scheduled.",
  "query": "market intelligence"
}
```

### GET `/api/trends?days=7&limit=20&skip=0`
Returns the top trending keywords in the configured window.

Response:
```json
{
  "days": 7,
  "items": [
    {"keyword": "market", "count": 24},
    {"keyword": "investment", "count": 18}
  ]
}
```

### GET `/api/insights?days=7`
Returns sentiment distribution, top sources, and categories.

Response:
```json
{
  "sentiment_distribution": {"positive": 12, "negative": 4, "neutral": 6},
  "top_sources": [{"source": "Reuters", "count": 8}],
  "top_categories": [{"category": "general", "count": 15}]
}
```

### GET `/api/search?q=keyword&page=1&size=10`
Search processed articles by keyword, source, title, or content.

Response:
```json
{
  "total": 35,
  "page": 1,
  "size": 10,
  "items": [
    {
      "title": "Market growth in Q2",
      "source": "Reuters",
      "url": "https://...",
      "published_at": "2026-04-24T12:30:00Z",
      "sentiment": "positive",
      "score": 12.4,
      "keywords": ["market", "growth"],
      "category": "general"
    }
  ]
}
```

### GET `/api/analytics/summary?days=7`
Returns daily counts and growth trends.

Response:
```json
{
  "daily_counts": [
    {"date": "2026-04-18", "count": 6},
    {"date": "2026-04-24", "count": 10}
  ],
  "growth_percentage": 66.67,
  "days": 7
}
```

## Running Locally

```bash
cd ai_market_intelligence
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Visit: `http://localhost:8000/api/docs`

## Deployment Guide

### MongoDB Atlas setup
1. Create a new project in Atlas.
2. Create a cluster and database user.
3. Add your IP address to the network access list.
4. Copy the connection string and set `MONGODB_URI`.

### Deploying to Render
1. Create a new Web Service.
2. Connect your repository.
3. Set the build command:
   ```bash
   pip install -r requirements.txt
   ```
4. Set the start command:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
5. Add environment variables: `NEWS_API_KEY`, `MONGODB_URI`, `MONGODB_DB`, optional `REDIS_URL`.

### Deploying to Railway
1. Create a new project and connect your Git repo.
2. Add `MONGODB_URI`, `NEWS_API_KEY`, `MONGODB_DB` in Environment.
3. Set the start command:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
4. Add optional Redis plugin and set `REDIS_URL`.

## Frontend Dashboard Idea

Build a dashboard that displays:
- trending keywords and topic clouds
- sentiment timelines
- daily article volume charts
- search and content preview cards with relevance scores

This backend can support a React/Vue dashboard consuming `/api/trends`, `/api/insights`, `/api/search`, and `/api/analytics/summary`.
