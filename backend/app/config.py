"""集中配置。留空 DeepSeek / embedding 端点时自动启用 dev stub。"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:zen@localhost:5432/zen"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    embedding_api_key: str = ""
    embedding_base_url: str = ""
    embedding_model: str = "bge-m3"
    embedding_dim: int = 1024

    retrieval_top_k: int = 5
    session_ttl_seconds: int = 3600
    deepen_max_turns: int = 20
    cors_origins: str = "*"

    @property
    def deepseek_stub(self) -> bool:
        return not self.deepseek_api_key

    @property
    def embedding_stub(self) -> bool:
        return not (self.embedding_api_key and self.embedding_base_url)


@lru_cache
def get_settings() -> Settings:
    return Settings()
