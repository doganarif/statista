from typing import List
from importlib import import_module
import logging

from src.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self) -> None:
        self.model_name = settings.embedding_model
        self.model = None
        self._initialize_model()

    def _initialize_model(self) -> None:
        try:
            SentenceTransformer = import_module(
                "sentence_transformers"
            ).SentenceTransformer
            logger.info("Loading embedding model %s…", self.model_name)
            self.model = SentenceTransformer(self.model_name)
            logger.info("Embedding model loaded")
        except Exception as exc:  # pragma: no cover
            logger.warning(
                "Falling back to dummy embedding model: %s", exc, exc_info=True
            )

    def generate_embedding(self, text: str) -> List[float]:
        return self._normalise(self.model.encode(text, convert_to_tensor=False))

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        raw = self.model.encode(texts, convert_to_tensor=False, show_progress_bar=True)
        return [self._normalise(vec) for vec in raw]

    def create_document_embedding(
        self, title: str, subject: str, description: str
    ) -> List[float]:
        combined = f"{title} {subject} {description}"
        return self.generate_embedding(combined)

    @staticmethod
    def _normalise(vec) -> List[float]:
        if hasattr(vec, "tolist"):
            vec = vec.tolist()
        if len(vec) == 1 and isinstance(vec[0], list):
            vec = vec[0]
        return vec


embedding_service: EmbeddingService
try:
    embedding_service = EmbeddingService()
except Exception as exc:  # pragma: no cover
    logger.error("Failed to initialise EmbeddingService: %s", exc)
    embedding_service = None  # type: ignore
