from unittest.mock import Mock, patch
from src.services.embedding_service import EmbeddingService
from src.utils.data_generator import MockDataGenerator


def test_mock_data_generator():
    data = MockDataGenerator.generate_data(count=10)

    assert len(data) == 10
    assert all(isinstance(item.id, int) for item in data)
    assert all(item.subject in MockDataGenerator.subjects for item in data)
    assert all(len(item.description) > 50 for item in data)


@patch("sentence_transformers.SentenceTransformer")
def test_embedding_service(mock_transformer):
    mock_model = Mock()
    mock_model.encode.return_value = [[0.1] * 384]
    mock_transformer.return_value = mock_model

    service = EmbeddingService()

    embedding = service.generate_embedding("test text")
    assert isinstance(embedding, list)
    assert len(embedding) == 384

    doc_embedding = service.create_document_embedding(
        title="Test Title", subject="Test Subject", description="Test Description"
    )
    assert isinstance(doc_embedding, list)

    mock_model.encode.assert_called()
