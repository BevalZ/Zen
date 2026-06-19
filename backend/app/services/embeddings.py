"""Embedding 客户端。未配置端点时启用确定性 hash stub（保证可重复，便于本地检索）。"""
import hashlib

import httpx

from app.config import get_settings

_settings = get_settings()


async def embed(text: str) -> list[float]:
    if _settings.embedding_stub:
        return _stub_embed(text)
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{_settings.embedding_base_url}/embeddings",
            headers={"Authorization": f"Bearer {_settings.embedding_api_key}"},
            json={"model": _settings.embedding_model, "input": text},
        )
        resp.raise_for_status()
        return resp.json()["data"][0]["embedding"]


def _stub_embed(text: str) -> list[float]:
    """确定性伪向量：对文本分词哈希散布到各维度。够本地跑通检索的相对排序。"""
    dim = _settings.embedding_dim
    vec = [0.0] * dim
    tokens = text.split() or [text]
    # 以 2-gram 字符增加语义粗粒度
    chars = list(text)
    grams = tokens + ["".join(p) for p in zip(chars, chars[1:])]
    for g in grams:
        h = int(hashlib.md5(g.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = sum(v * v for v in vec) ** 0.5 or 1.0
    return [v / norm for v in vec]
