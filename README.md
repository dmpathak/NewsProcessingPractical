# News Processing API 
```uv, FastAPI, postgres DB, sqlalchemy, pydantic, alembic, celery, redis, beautifulsoup4, docker, pytest```

A FastAPI service for collecting news articles by scraping article from provided url and get title and content, and processing articles asynchronously with Celery. Processing generates a short summary and assigns a category using category keywords already stored in DB.

## Features

- Create and list news categories.
- Create articles manually or scrape them from a URL.
- Filter articles by company and processing status.
- Generate summaries and classify articles in a background Celery task.
- PostgreSQL for application data and Redis as the Celery broker/result backend.
- Alembic migrations and a pytest test suite.

## Requirements

- Python 3.13 (or a compatible recent Python version)
- [`uv`](https://docs.astral.sh/uv/)
- Docker, for PostgreSQL and Redis

## Installation

```bash
git clone git@github.com:dmpathak/NewsProcessingPractical.git
cd NewsProcessingPractical
uv venv -p 3.13 .venv-newsprocessing
source .venv-newsprocessing/bin/activate
uv pip install -r requirements.txt
```

## Start the services

Start PostgreSQL:

```bash
docker run -d \
  --name fastapi_news_processing \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=fastapi_news_processing \
  -p 5433:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:16
```

Start Redis:

```bash
docker run -d \
  --name fastapi_news_redis \
  -p 6380:6379 \
  -v redis_data:/data \
  redis:7 redis-server --appendonly yes
```

Check Redis and migrate the database:

```bash
docker exec -it fastapi_news_redis redis-cli ping
# Expected output: PONG
alembic upgrade head
```

The application is configured for PostgreSQL at `localhost:5433` and Redis at `localhost:6380`. If these values change, update `database.py`, `alembic.ini`, and `celery_worker.py`.

## Run the application

Use separate terminals for the API and Celery worker. Activate the virtual environment in each terminal.

Terminal 1 — FastAPI:

```bash
uvicorn main:app --reload
```

Terminal 2 — Celery worker:

```bash
celery -A celery_worker worker --loglevel=info
```

The API is available at `http://localhost:8000`.

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API workflow

### 1. Create categories

Create the fallback category first, followed by categories with keywords:

```bash
curl -X POST http://localhost:8000/categories \
  -H 'Content-Type: application/json' \
  -d '{"name":"other","keywords":""}'

curl -X POST http://localhost:8000/categories \
  -H 'Content-Type: application/json' \
  -d '{"name":"technology","keywords":"technology, software, computer, ai, internet, cybersecurity, cloud, data"}'
```

List categories with `GET /categories`.

### 2. Scrape an article

Send a URL as a query parameter. The article is saved with `pending` status:

```bash
curl -X POST 'http://localhost:8000/articles/scrape?url=https://en.wikipedia.org/wiki/Cloud_computing'
```

Other example URLs:

- `https://en.wikipedia.org/wiki/Electric_vehicle`
- `https://en.wikipedia.org/wiki/Financial_technology`
- `https://en.wikipedia.org/wiki/Artificial_intelligence`

You can also create an article directly with `POST /articles`:

```bash
curl -X POST http://localhost:8000/articles \
  -H 'Content-Type: application/json' \
  -d '{"company_name":"Example News","title":"Example article","url":"https://example.com/article","content":"Article content goes here."}'
```

### 3. Process an article

Replace `<article_id>` with the ID returned when the article was created:

```bash
curl -X POST http://localhost:8000/articles/<article_id>/process
```

This queues a Celery task. The worker classifies the article, creates a summary from its first two sentences, and updates the status to `completed`. If processing fails, the status becomes `failed`.

List articles with:

```bash
curl 'http://localhost:8000/articles?offset=0&limit=20'
```

Optional filters include `company_name` and `status` (`pending`, `processing`, `completed`, or `failed`).

## Tests

The tests use a temporary SQLite database and do not require the PostgreSQL or Redis containers:

```bash
pytest
```

## Useful database commands

```bash
docker exec -it fastapi_news_processing psql \
  -U postgres -d fastapi_news_processing
```

Then list tables with:

```sql
\dt
```

## Project structure

```text
main.py                      FastAPI application
routers/                     API endpoints
models/                      SQLAlchemy models
schemas/                     Pydantic request/response schemas
utils/scrape_article.py      Article scraping logic
utils/classify_article.py    Summary and classification task
celery_worker.py             Celery configuration
database.py                  Database connection and sessions
alembic_migration/           Database migration files
tests/                       Automated tests
```
