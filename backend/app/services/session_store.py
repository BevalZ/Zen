"""深入会话的内存存储（零留存：仅内存 + TTL，进程重启即清）。
生产环境建议换 Redis 并保持同样的"用完即弃、不落库"语义。"""
import time
import uuid

from app.config import get_settings

_settings = get_settings()
# session_id -> {"history": [...], "turn": int, "expires": float, "card": dict|None}
_STORE: dict[str, dict] = {}


def _now() -> float:
    return time.time()


def _gc() -> None:
    expired = [k for k, v in _STORE.items() if v["expires"] < _now()]
    for k in expired:
        _STORE.pop(k, None)


def create(card: dict | None, opening_user: str, opening_reply: str) -> str:
    _gc()
    sid = uuid.uuid4().hex
    _STORE[sid] = {
        "history": [
            {"role": "user", "content": opening_user},
            {"role": "assistant", "content": opening_reply},
        ],
        "turn": 0,
        "card": card,
        "expires": _now() + _settings.session_ttl_seconds,
    }
    return sid


def get(sid: str) -> dict | None:
    _gc()
    s = _STORE.get(sid)
    if s and s["expires"] >= _now():
        return s
    return None


def append(sid: str, user_msg: str, assistant_msg: str) -> None:
    s = _STORE.get(sid)
    if not s:
        return
    s["history"] += [
        {"role": "user", "content": user_msg},
        {"role": "assistant", "content": assistant_msg},
    ]
    s["turn"] += 1
    s["expires"] = _now() + _settings.session_ttl_seconds


def drop(sid: str) -> None:
    _STORE.pop(sid, None)
