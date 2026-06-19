"""Pydantic 请求/响应模型。"""
from pydantic import BaseModel, Field

Mode = str  # "沉静之镜" | "慰藉之茶" | "棒喝之师"


class InsightRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="用户此刻的困惑")
    mode: Mode = "沉静之镜"


class CardOut(BaseModel):
    id: str
    school: str
    source: str
    author: str
    translator: str | None
    original: str
    paraphrase: str


class InsightResponse(BaseModel):
    crisis: bool = False
    # crisis=True 时填充
    crisis_message: str | None = None
    hotlines: list[dict] | None = None
    # 正常时填充
    card: CardOut | None = None
    mirror: str | None = None         # 映照（1-2 句）
    guiding_question: str | None = None  # 引导问
    session_id: str | None = None     # 用于后续 deepen


class DeepenRequest(BaseModel):
    session_id: str
    text: str = Field(..., min_length=1, max_length=2000)
    mode: Mode = "沉静之镜"


class DeepenResponse(BaseModel):
    crisis: bool = False
    crisis_message: str | None = None
    hotlines: list[dict] | None = None
    reply: str | None = None
    turn: int = 0
    max_turns: int = 20
    suggest_synthesis: bool = False   # 是否到了主动提议归纳的轮次
    ended: bool = False               # 是否已达硬上限


class SynthesizeRequest(BaseModel):
    session_id: str
    mode: Mode = "沉静之镜"


class SynthesizeResponse(BaseModel):
    synthesis: str
