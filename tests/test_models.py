import pytest
from datetime import datetime
from pydantic import ValidationError
from src.models.data_schema import MockDataSchema, SearchQuery, SearchResult


def test_mock_data_schema():
    data = MockDataSchema(
        id=1,
        title="Test Title",
        subject="Test Subject",
        description="Test Description",
        link="https://example.com",
        date=datetime.now(),
    )

    assert data.id == 1
    assert data.title == "Test Title"
    assert isinstance(data.date, datetime)


def test_search_query_validation():
    query = SearchQuery(query="test search", limit=10)
    assert query.query == "test search"
    assert query.limit == 10

    with pytest.raises(ValidationError):
        SearchQuery(query="", limit=5)

    with pytest.raises(ValidationError):
        SearchQuery(query="test", limit=100)


def test_search_result_score_validation():
    item = MockDataSchema(
        id=1,
        title="Test",
        subject="Test",
        description="Test",
        link="https://test.com",
        date=datetime.now(),
    )

    result = SearchResult(item=item, similarity_score=0.85)
    assert result.similarity_score == 0.85

    with pytest.raises(ValidationError):
        SearchResult(item=item, similarity_score=1.5)

    with pytest.raises(ValidationError):
        SearchResult(item=item, similarity_score=-0.1)
