"""灌入样板语料并生成 embedding。

用法（在 backend 目录下）：
    python -m app.seed.load_seed

embedding 文本 = themes + life_situations + emotions + paraphrase（与检索 query 同空间）。
建库与查询必须用同一 embedding 模型；换模型需重跑本脚本全量重建。
"""
import asyncio
import json
from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert

from app.db import SessionLocal
from app.models import ClassicCard
from app.services import embeddings

_SEED_DIR = Path(__file__).parent


def _load_files() -> list[dict]:
    cards: list[dict] = []
    for f in sorted(_SEED_DIR.glob("cards_part*.json")):
        cards.extend(json.loads(f.read_text(encoding="utf-8")))
    return cards


def _embed_text(card: dict) -> str:
    parts = (
        card.get("themes", [])
        + card.get("life_situations", [])
        + card.get("emotions", [])
        + [card.get("paraphrase", "")]
    )
    return " ".join(parts)


async def main() -> None:
    cards = _load_files()
    print(f"读取 {len(cards)} 张卡片，开始生成 embedding…")

    async with SessionLocal() as db:
        for card in cards:
            vec = await embeddings.embed(_embed_text(card))
            values = {
                "id": card["id"],
                "school": card["school"],
                "source": card["source"],
                "author": card["author"],
                "translator": card.get("translator"),
                "original": card["original"],
                "paraphrase": card["paraphrase"],
                "themes": card.get("themes", []),
                "life_situations": card.get("life_situations", []),
                "emotions": card.get("emotions", []),
                "mode_fit": card.get("mode_fit", []),
                "sensitivity": card.get("sensitivity", "low"),
                "enabled": card.get("enabled", True),
                "verified_by": card.get("verified_by"),
                "embedding": vec,
            }
            stmt = insert(ClassicCard).values(**values)
            # upsert：重跑可覆盖
            stmt = stmt.on_conflict_do_update(
                index_elements=[ClassicCard.id],
                set_={k: v for k, v in values.items() if k != "id"},
            )
            await db.execute(stmt)
        await db.commit()

    enabled = sum(1 for c in cards if c.get("enabled", True))
    print(f"完成：{len(cards)} 张已入库（启用 {enabled}，下线 {len(cards) - enabled}）。")


if __name__ == "__main__":
    asyncio.run(main())
