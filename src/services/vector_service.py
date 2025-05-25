from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
)
from src.config import settings
from src.models.data_schema import MockDataSchema, SearchResult
from src.services.embedding_service import embedding_service
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class VectorService:
    def __init__(self):
        self.client = None
        self.collection_name = settings.collection_name
        self._initialize_client()

    def _initialize_client(self) -> None:
        try:
            self.client = QdrantClient(
                host=settings.qdrant_host, port=settings.qdrant_port
            )
            logger.info(
                f"Connected to Qdrant at {settings.qdrant_host}:{settings.qdrant_port}"
            )
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise

    def create_collection(self) -> None:
        try:
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]

            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=settings.vector_size, distance=Distance.COSINE
                    ),
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.info(f"Collection {self.collection_name} already exists")
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise

    def index_data(self, data: List[MockDataSchema]) -> None:
        try:
            points = []

            for item in data:
                embedding = embedding_service.create_document_embedding(
                    title=item.title, subject=item.subject, description=item.description
                )

                point = PointStruct(
                    id=item.id,
                    vector=embedding,
                    payload={
                        "id": item.id,
                        "title": item.title,
                        "subject": item.subject,
                        "description": item.description,
                        "link": item.link,
                        "date": item.date.isoformat(),
                    },
                )
                points.append(point)

            self.client.upsert(collection_name=self.collection_name, points=points)
            logger.info(f"Indexed {len(points)} documents")

        except Exception as e:
            logger.error(f"Failed to index data: {e}")
            raise

    def search(self, query: str, limit: int = 5) -> List[SearchResult]:
        try:
            query_embedding = embedding_service.generate_embedding(query)

            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
            )

            results = []
            for hit in search_result:
                payload = hit.payload
                payload["date"] = datetime.fromisoformat(payload["date"])

                item = MockDataSchema(**payload)
                result = SearchResult(item=item, similarity_score=hit.score)
                results.append(result)

            return results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise

    def get_collection_info(self) -> Dict[str, Any]:
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status,
                "config": info.config,
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {e}")
            raise

    def delete_collection(self) -> None:
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to delete collection: {e}")
            raise


vector_service = VectorService()
