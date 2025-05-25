import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from src.main import app
from src.models.data_schema import MockDataSchema, SearchResult
from datetime import datetime

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
    assert response.json()["message"] == "Welcome to Statista API"


@patch("src.api.endpoints.vector_service")
def test_health_endpoint(mock_vector_service):
    mock_vector_service.get_collection_info.return_value = {
        "vectors_count": 100,
        "points_count": 100,
        "status": "green",
        "config": {},
    }

    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["vector_db"]["connected"] is True


@patch("src.api.endpoints.vector_service")
def test_search_endpoint(mock_vector_service):
    mock_results = [
        SearchResult(
            item=MockDataSchema(
                id=1,
                title="E-commerce market share in Europe (2023)",
                subject="E-commerce",
                description="Test description",
                link="https://statista.com/1",
                date=datetime.now(),
            ),
            similarity_score=0.95,
        )
    ]

    mock_vector_service.search.return_value = mock_results

    response = client.get("/find", params={"query": "e-commerce europe"})
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "e-commerce europe"
    assert len(data["results"]) == 1
    assert data["results"][0]["similarity_score"] == 0.95


def test_search_endpoint_validation():
    response = client.get("/find", params={"query": ""})
    assert response.status_code == 422

    response = client.get("/find", params={"query": "test", "limit": 100})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_stream_search_endpoint():
    with patch("src.api.endpoints.vector_service") as mock_vector_service:
        mock_results = [
            SearchResult(
                item=MockDataSchema(
                    id=i,
                    title=f"Test result {i}",
                    subject="Test",
                    description=f"Description {i}",
                    link=f"https://statista.com/{i}",
                    date=datetime.now(),
                ),
                similarity_score=0.9 - (i * 0.1),
            )
            for i in range(3)
        ]

        mock_vector_service.search.return_value = mock_results

        response = client.get("/stream/find", params={"query": "test query"})
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/x-ndjson"

        lines = response.text.strip().split("\n")
        assert len(lines) == 3

        import json

        first_result = json.loads(lines[0])
        assert first_result["index"] == 1
