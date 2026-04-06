# Financial Market Intelligence Platform

End-to-end financial data pipeline using **Medallion Architecture** (Bronze → Silver → Gold) with LLM-powered analysis via OpenAI.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   BRONZE    │────▶│    SILVER    │────▶│    GOLD     │
│  Raw News   │     │ Clean + LLM  │     │  Insights   │
│  Ingestion  │     │ Enrichment   │     │  Generation │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │  pgvector   │
                    │  Embeddings │
                    └──────┬──────┘
                           │
                    ┌──────┴──────┐
                    │  RAG Chat   │
                    │  + Agents   │
                    └─────────────┘
```

### Layers

- **Bronze**: Raw ingestion from NewsAPI (or mock data). Stores JSON to `data/bronze/`.
- **Silver**: HTML cleaning, LLM summarization, category classification, entity extraction, embedding generation. Persisted to PostgreSQL + pgvector.
- **Gold**: Daily market insights, trend analysis, topic clustering via GPT-4.

### AI Agents

| Agent | Focus | Category Filter |
|-------|-------|----------------|
| MacroEconomyAgent | Central banks, rates, inflation, GDP | `macro` |
| CommoditiesAgent | Oil, metals, agriculture | `commodities` |
| EquitiesAgent | Stocks, earnings, sectors | `equities` |

## Quick Start

### 1. Clone and configure

```bash
cp .env.example .env
# Edit .env with your OPENAI_API_KEY (required) and NEWS_API_KEY (optional)
```

### 2. Run with Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### 3. Seed data

```bash
# Run the full pipeline (bronze → silver → gold)
docker-compose exec api python -m pipelines.orchestrator
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

### Get News
```bash
# All news
curl http://localhost:8000/api/v1/news

# Filter by category
curl "http://localhost:8000/api/v1/news?category=macro&limit=5"
```

### Get Insights
```bash
curl http://localhost:8000/api/v1/insights
```

### Chat (RAG)
```bash
# General query
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the latest trends in oil prices?"}'

# With specific agent
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "Analyze recent Fed policy decisions", "agent": "macro"}'
```

## Running Pipelines Individually

```bash
# Bronze only
python -m pipelines.bronze.ingest

# Silver only
python -m pipelines.silver.process

# Gold only
python -m pipelines.gold.insights

# Full pipeline
python -m pipelines.orchestrator
```

## Tech Stack

- **Python 3.13** + **FastAPI**
- **PostgreSQL 16** with **pgvector** for vector similarity search
- **Redis** for optional caching
- **OpenAI** GPT-4 + text-embedding-3-large
- **Prefect** for pipeline orchestration
- **Docker Compose** for local deployment

## Project Structure

```
project/
├── app/
│   ├── api/          # FastAPI routes
│   ├── core/         # Config, DB, logging, Redis
│   ├── models/       # SQLAlchemy models (News, Embedding, Insight)
│   ├── schemas/      # Pydantic request/response schemas
│   ├── services/     # Business logic (ingestion, processing, embedding, insight)
│   └── agents/       # Specialized AI agents (macro, commodities, equities)
├── pipelines/
│   ├── bronze/       # Raw data ingestion
│   ├── silver/       # Cleaning + LLM enrichment
│   └── gold/         # Insight generation
├── data/             # Medallion layer data storage
├── tests/            # Pytest test suite
├── docker-compose.yml
└── Dockerfile
```

## Future Improvements

- Streaming chat responses via SSE/WebSocket
- Scheduled pipeline runs with Prefect Cloud
- Multi-source ingestion (SEC filings, earnings transcripts, social media)
- Fine-tuned embedding models for financial domain
- User authentication and rate limiting
- Dashboard UI with real-time market intelligence
- Alerting system for significant market events
