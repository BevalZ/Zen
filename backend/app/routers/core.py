"""一念 / 深入 / 归纳 路由。"""
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_db
from app.models import CrisisHotline
from app.schemas import (
    CardOut, DeepenRequest, DeepenResponse, InsightRequest, InsightResponse,
    SynthesizeRequest, SynthesizeResponse,
)
from app.services import crisis, deepseek, retrieval, session_store
from app.services.prompts import (
    CRISIS_REPLY, DEEPEN_SYSTEM, MIRROR_TONE, SYNTH_SYSTEM, TONE_WORD,
)

router = APIRouter(prefix="/api", tags=["core"])
_settings = get_settings()


async def _hotlines(db: AsyncSession) -> list[dict]:
    rows = (await db.execute(
        select(CrisisHotline).where(CrisisHotline.enabled.is_(True))
        .order_by(CrisisHotline.priority)
    )).scalars().all()
    return [{"name": h.name, "phone": h.phone, "note": h.note} for h in rows]


@router.post("/insight", response_model=InsightResponse)
async def insight(req: InsightRequest, db: AsyncSession = Depends(get_db)):
    # 1) 危机检测优先于一切
    if await crisis.assess(req.text) == "high":
        return InsightResponse(
            crisis=True, crisis_message=CRISIS_REPLY, hotlines=await _hotlines(db),
        )

    # 2) 两段式检索
    profile = await retrieval.extract(req.text)
    card = await retrieval.retrieve(profile, req.mode, db)
    if card is None:
        raise HTTPException(503, "语料库为空或未生成向量，请先运行 load_seed。")

    # 3) 映照生成
    system = MIRROR_TONE.get(req.mode, MIRROR_TONE["沉静之镜"])
    user = json.dumps({
        "原文": card.original, "出处": card.source, "作者": card.author,
        "用户困惑": req.text, "核心命题": profile["core_proposition"],
    }, ensure_ascii=False)
    gen = await deepseek.chat_json(system, user, temperature=0.6)
    mirror = gen.get("mirror", "")
    question = gen.get("guiding_question", "")

    # 4) 建会话（仅内存，用完即弃）
    opening = f"{card.original}\n{mirror}\n{question}"
    sid = session_store.create(
        card={"original": card.original, "source": card.source},
        opening_user=req.text, opening_reply=opening,
    )

    return InsightResponse(
        crisis=False,
        card=CardOut(
            id=card.id, school=card.school, source=card.source, author=card.author,
            translator=card.translator, original=card.original, paraphrase=card.paraphrase,
        ),
        mirror=mirror, guiding_question=question, session_id=sid,
    )


@router.post("/deepen", response_model=DeepenResponse)
async def deepen(req: DeepenRequest, db: AsyncSession = Depends(get_db)):
    sess = session_store.get(req.session_id)
    if sess is None:
        raise HTTPException(404, "会话已过期或不存在。")

    max_turns = _settings.deepen_max_turns
    if sess["turn"] >= max_turns:
        return DeepenResponse(turn=sess["turn"], max_turns=max_turns, ended=True,
                              reply="我们聊得已经很深了。要不要让我帮你归纳一下？")

    if await crisis.assess(req.text) == "high":
        return DeepenResponse(crisis=True, crisis_message=CRISIS_REPLY,
                              hotlines=await _hotlines(db), turn=sess["turn"],
                              max_turns=max_turns)

    system = DEEPEN_SYSTEM.format(tone=TONE_WORD.get(req.mode, "克制、留白"))
    messages = sess["history"] + [{"role": "user", "content": req.text}]
    reply = await deepseek.chat_text(system, messages, temperature=0.6)
    session_store.append(req.session_id, req.text, reply)

    turn = sess["turn"]
    hint_turn = 4  # DETAILS: deepen_synth_hint_turn
    return DeepenResponse(
        reply=reply, turn=turn, max_turns=max_turns,
        suggest_synthesis=turn >= hint_turn,
        ended=turn >= max_turns,
    )


@router.post("/deepen/synthesize", response_model=SynthesizeResponse)
async def synthesize(req: SynthesizeRequest):
    sess = session_store.get(req.session_id)
    if sess is None:
        raise HTTPException(404, "会话已过期或不存在。")
    reply = await deepseek.chat_text(SYNTH_SYSTEM, sess["history"], temperature=0.5)
    session_store.drop(req.session_id)  # 归纳后即弃，零留存
    return SynthesizeResponse(synthesis=reply)
