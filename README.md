![Statista API Demo — Vector search over sample market data](.github/cover.png)

## Statista API Demo

A minimal demo HTTP service providing vector search over mock market statistics.

---

### Requirements

* Python 3.10+
* Docker & Docker Compose (for Qdrant)

---

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Start Qdrant
docker-compose up -d

# Run service
env $(cat .env) && uvicorn src.main:app --reload
```

---

### Usage

* **Root**: `GET /` → basic info
* **Health**: `GET /health`
* **Stats**: `GET /stats`
* **Search**: `GET /find?query=<text>&limit=<n>`
* **Stream**: `GET /stream/find?query=<text>&limit=<n>` (NDJSON)

---

### Testing

```bash
pytest
```
