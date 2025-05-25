from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Qdrant settings
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    collection_name: str = "statista_data"

    # Embedding settings
    embedding_model: str = "all-MiniLM-L6-v2"
    vector_size: int = 384

    # API settings
    api_title: str = "Statista API"
    api_version: str = "1.0.0"
    api_description: str = "REST API for Statista"

    default_search_limit: int = 5
    stream_search_limit: int = 15

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
