"""公开元数据：热线、配置。"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models import CrisisHotline, RuntimeConfig

router = APIRouter(prefix="/api/meta", tags=["meta"])


@router.get("/hotlines")
async def hotlines(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(
        select(CrisisHotline).where(CrisisHotline.enabled.is_(True))
        .order_by(CrisisHotline.priority)
    )).scalars().all()
    return [{"name": h.name, "phone": h.phone, "note": h.note} for h in rows]


# 仅暴露客户端需要的公开配置（额度/价格/轮数）。
_PUBLIC_KEYS = {
    "free_daily_insights", "ad_reward_per_video", "ad_max_videos_per_day",
    "ad_balance_cap", "free_deepen_lifetime", "free_record_cap",
    "deepen_max_turns", "price", "trial_days",
}


@router.get("/config")
async def config(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(RuntimeConfig))).scalars().all()
    return {r.key: r.value for r in rows if r.key in _PUBLIC_KEYS}
