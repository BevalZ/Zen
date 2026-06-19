"""两段式检索：命题提炼 → pgvector 近邻 + 模式加权（对应 PRD §3.4, DETAILS §6.2）。"""
from sqlalchemy import select, text as sql_text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import ClassicCard
from app.services import deepseek, embeddings
from app.services.prompts import EXTRACT_SYSTEM

_settings = get_settings()


async def extract(user_text: str) -> dict:
    """第一段：提炼核心命题 + 主题/情绪/处境。"""
    data = await deepseek.chat_json(EXTRACT_SYSTEM, user_text, temperature=0.2)
    return {
        "core_proposition": data.get("core_proposition", user_text),
        "themes": data.get("themes", []),
        "emotions": data.get("emotions", []),
        "situation": data.get("situation", ""),
    }


async def retrieve(profile: dict, mode: str, db: AsyncSession) -> ClassicCard | None:
    """第二段：用提炼出的语义做向量检索 + 模式加权，取最佳卡片。"""
    query_str = " ".join([
        profile.get("core_proposition", ""),
        profile.get("situation", ""),
        *profile.get("themes", []),
        *profile.get("emotions", []),
    ]).strip()
    qvec = await embeddings.embed(query_str)

    # cosine 距离升序取 Top-K（仅 enabled 卡片）
    k = _settings.retrieval_top_k
    stmt = (
        select(ClassicCard, ClassicCard.embedding.cosine_distance(qvec).label("dist"))
        .where(ClassicCard.enabled.is_(True))
        .where(ClassicCard.embedding.isnot(None))
        .order_by(sql_text("dist"))
        .limit(k)
    )
    rows = (await db.execute(stmt)).all()
    if not rows:
        return None

    # 模式加权：mode_fit 命中当前模式的卡片，距离打个折（更优先）
    def score(card: ClassicCard, dist: float) -> float:
        bonus = 0.85 if mode in (card.mode_fit or []) else 1.0
        return dist * bonus

    best = min(rows, key=lambda r: score(r[0], r[1]))
    return best[0]
