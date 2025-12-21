from __future__ import annotations

# === Rating (оценки/рейтинг) ===

from datetime import datetime  # created_at
from typing import Optional  # типизация

from sqlalchemy import UniqueConstraint, CheckConstraint  # ограничения БД
from sqlmodel import SQLModel, Field, Relationship  # ORM


class Rating(SQLModel, table=True):
    """Оценка для статьи/комментария."""

    __tablename__ = "rating"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    user_id: int = Field(foreign_key="users.id", index=True)  # Кто поставил

    entity_type: str = Field(max_length=20, index=True)  # 'article' | 'comment'
    entity_id: int = Field(index=True)  # id сущности (article.id или comment.id)

    score: int = Field(index=True)  # Значение рейтинга

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    # ===== Relationships =====
    user: Optional["User"] = Relationship(back_populates="ratings")

    # ===== Ограничения БД =====
    __table_args__ = (
        # Один пользователь — одна оценка на одну сущность
        UniqueConstraint("user_id", "entity_type", "entity_id", name="uq_rating_user_entity"),
        # entity_type строго ограничен двумя значениями
        CheckConstraint("entity_type IN ('article', 'comment')", name="ck_rating_entity_type"),
        # Если мы решим ставить в score лайк/дизлайк — расскоментровать:
        # CheckConstraint("score IN (-1, 1)", name="ck_rating_score_like_dislike"),
    )