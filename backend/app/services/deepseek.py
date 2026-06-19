"""DeepSeek 客户端。未配置 API key 时启用 dev stub（返回合理的假数据，便于跑通流程）。"""
import json
import re

import httpx

from app.config import get_settings

_settings = get_settings()


async def chat_json(system: str, user: str, temperature: float = 0.4) -> dict:
    """调用 DeepSeek，期望返回 JSON 对象。"""
    raw = await _chat(system, user, temperature)
    return _extract_json(raw)


async def chat_text(system: str, messages: list[dict], temperature: float = 0.6) -> str:
    """多轮对话，返回纯文本。messages: [{role, content}, ...]"""
    if _settings.deepseek_stub:
        return _stub_text(system, messages)
    payload = [{"role": "system", "content": system}, *messages]
    return await _post(payload, temperature)


async def _chat(system: str, user: str, temperature: float) -> str:
    if _settings.deepseek_stub:
        return _stub_json(system, user)
    return await _post(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature,
    )


async def _post(messages: list[dict], temperature: float) -> str:
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{_settings.deepseek_base_url}/chat/completions",
            headers={"Authorization": f"Bearer {_settings.deepseek_api_key}"},
            json={"model": _settings.deepseek_model, "messages": messages,
                  "temperature": temperature},
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


def _extract_json(raw: str) -> dict:
    m = re.search(r"\{.*\}", raw, re.DOTALL)
    return json.loads(m.group(0)) if m else {}


# ---------- dev stubs ----------
def _stub_json(system: str, user: str) -> str:
    if "安全分级" in system:
        return '{"risk": "none", "type": ""}'
    if "分析模块" in system:  # 命题提炼
        return ('{"core_proposition": "（stub）对当下处境的困惑", '
                '"themes": ["意义", "接纳"], "emotions": ["迷茫"], '
                '"situation": "面对选择感到迷茫"}')
    # 映照
    return ('{"mirror": "（stub映照）你说的累，或许是心在该停时仍被拽着不停。", '
            '"guiding_question": "如果此刻什么都不必做，你最想停在哪里？"}')


def _stub_text(system: str, messages: list[dict]) -> str:
    if "归纳" in system:
        return "（stub归纳）你似乎已经隐约知道答案，只是还没允许自己承认。"
    return "（stub追问）你说的“应该”，是谁定的标准？"
