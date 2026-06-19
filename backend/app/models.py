"""ORM 模型。仅语料 + 配置 + 热线；不存任何用户数据。"""
from pgvector.sqlalchemy import Vector
from sqlalchemy import ARRAY, Boolean, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.config import get_settings

_DIM = get_settings().embedding_dim


class Base(DeclarativeBase):
    pass


class ClassicCard(Base):
    __tablename__ = "classic_cards"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    school: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(Text)
    author: Mapped[str] = mapped_column(Text)
    translator: Mapped[str | None] = mapped_column(Text, nullable=True)
    original: Mapped[str] = mapped_column(Text)
    paraphrase: Mapped[str] = mapped_column(Text)
    themes: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    life_situations: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    emotions: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    mode_fit: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    sensitivity: Mapped[str] = mapped_column(String, default="low")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    verified_by: Mapped[str | None] = mapped_column(Text, nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(_DIM), nullable=True)


class RuntimeConfig(Base):
    __tablename__ = "runtime_config"
    key: Mapped[str] = mapped_column(Text, primary_key=True)
    value: Mapped[dict] = mapped_column(JSONB)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class CrisisHotline(Base):
    __tablename__ = "crisis_hotlines"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(Text)
    phone: Mapped[str] = mapped_column(Text)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[int] = mapped_column(Integer, default=100)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
