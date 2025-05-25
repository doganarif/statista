import asyncio

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from typing import Optional
import json
import logging

from starlette.concurrency import run_in_threadpool

from src.models.data_schema import SearchResponse, StreamSearchResult
from src.services.vector_service import vector_service
from src.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get(
    "/find", response_model=SearchResponse, summary="Search for relevant statistics"
)
async def search_endpoint(
    query: str = Query(..., description="Natural language search query", min_length=1),
    limit: Optional[int] = Query(
        settings.default_search_limit,
        ge=1,
        le=50,
        description="Number of results to return",
    ),
):
    try:
        results = vector_service.search(query=query, limit=limit)
        return SearchResponse(query=query, results=results, total_results=len(results))
    except Exception as exc:
        logger.error("Search endpoint error: %s", exc)
        raise HTTPException(status_code=500, detail=f"Search failed: {exc}") from exc


@router.get("/stream/find", summary="Stream search results progressively")
async def stream_search_endpoint(
    query: str = Query(..., description="Natural language search query", min_length=1),
    limit: Optional[int] = Query(
        settings.stream_search_limit,
        ge=1,
        le=settings.stream_search_limit,
        description="Number of results to return",
    ),
):
    async def generate_stream():
        try:
            results = await run_in_threadpool(vector_service.search, query, limit)
            total = len(results)

            for index, result in enumerate(results, start=1):
                frame = StreamSearchResult(
                    item=result.item,
                    similarity_score=result.similarity_score,
                    index=index,
                    total=total,
                )

                json_line = frame.model_dump_json() + "\n"
                yield json_line.encode("utf-8")
                yield b""

                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            logger.info("Client disconnected during streaming")
            raise
        except Exception as exc:
            logger.error("Stream search error: %s", exc, exc_info=True)
            error_frame = json.dumps({"type": "error", "message": str(exc)}) + "\n"
            yield error_frame.encode("utf-8")

    return StreamingResponse(
        generate_stream(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate, private",
            "Pragma": "no-cache",
            "Expires": "0",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
            "Content-Encoding": "identity",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/health", summary="Health check endpoint")
async def health_check():
    try:
        info = vector_service.get_collection_info()
        return {
            "status": "healthy",
            "service": "Statista API",
            "vector_db": {
                "connected": True,
                "collection": settings.collection_name,
                "vectors_count": info["vectors_count"],
            },
        }
    except Exception as exc:
        logger.error("Health check failed: %s", exc)
        raise HTTPException(
            status_code=503, detail=f"Service unhealthy: {exc}"
        ) from exc


@router.get("/stats", summary="Get collection statistics")
async def get_statistics():
    try:
        info = vector_service.get_collection_info()
        return {
            "collection_name": settings.collection_name,
            "total_documents": info["vectors_count"],
            "embedding_model": settings.embedding_model,
            "vector_size": settings.vector_size,
            "status": info["status"],
        }
    except Exception as exc:
        logger.error("Failed to get statistics: %s", exc)
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve statistics: {exc}"
        ) from exc
