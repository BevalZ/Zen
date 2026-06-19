"""FastAPI 入口。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import core, meta

_settings = get_settings()

app = FastAPI(
    title="悟 / Zen API",
    version="0.1.0",
    description="薄客户端架构后端：危机检测 → 两段式检索 → 模式映照/深入/归纳。",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(core.router)
app.include_router(meta.router)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "deepseek_stub": _settings.deepseek_stub,
        "embedding_stub": _settings.embedding_stub,
    }
