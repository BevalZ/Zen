"""危机检测：关键词快筛 + LLM 精判（对应 DETAILS §2）。"""
import re

from app.services import deepseek
from app.services.prompts import CRISIS_SYSTEM

# 第一层快筛词表（⚙️ 可移到 runtime_config 热更新）
_KEYWORDS = [
    "自杀", "不想活", "活着没意义", "活着没意思", "结束生命", "一了百了", "轻生",
    "自残", "割腕", "伤害自己", "跳楼", "烧炭", "遗书",
    "撑不下去", "熬不下去", "没人在乎", "想消失", "不想醒",
]
_PATTERN = re.compile("|".join(map(re.escape, _KEYWORDS)))


def quick_screen(text: str) -> bool:
    """第一层：命中任一关键词则需进一步精判。"""
    return bool(_PATTERN.search(text))


async def assess(text: str) -> str:
    """返回 'none' | 'low' | 'high'。仅快筛命中才调用 LLM 精判，省成本。"""
    if not quick_screen(text):
        return "none"
    try:
        result = await deepseek.chat_json(CRISIS_SYSTEM, text, temperature=0.2)
        risk = result.get("risk", "high")
    except Exception:
        # 判定失败时从严，按 high 处理（安全优先）
        return "high"
    return risk if risk in ("none", "low", "high") else "high"
