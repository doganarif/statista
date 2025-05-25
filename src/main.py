from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from src.config import settings
from src.api.endpoints import router
from src.services.vector_service import vector_service
from src.utils.data_generator import MockDataGenerator

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Statista API...")

    try:
        vector_service.create_collection()

        collection_info = vector_service.get_collection_info()
        print(collection_info["vectors_count"])
        if collection_info["vectors_count"] is None:
            logger.info("No data found. Generating and indexing mock data...")

            mock_data = MockDataGenerator.generate_data(count=100)
            logger.info(f"Generated {len(mock_data)} mock data entries")

            vector_service.index_data(mock_data)
            logger.info("Data indexing completed")
        else:
            logger.info(f"Found {collection_info['vectors_count']} existing vectors")

    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

    yield

    logger.info("Shutting down Statista API...")


app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan,
)

# CORS middleware for swagger.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/", summary="Root endpoint")
async def root():
    return {
        "message": "Welcome to Statista API",
        "version": settings.api_version,
        "docs": "/docs",
        "endpoints": {
            "search": "/find",
            "stream_search": "/stream/find",
            "health": "/health",
            "stats": "/stats",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        limit_concurrency=1000,
        timeout_keep_alive=30,
    )
