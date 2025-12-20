from __future__ import annotations

# === Comments (комментарии) ===
# Поддержка вложенности (parent_id) + soft-delete (deleted_at)

from datetime import datetime  # created_at/deleted_at
from typing import Optional, List  # типизация

from sqlmodel import SQLModel, Field, Relationship  # ORM


class Comment(SQLModel, table=True):
    """Комментарий к статье (с поддержкой дерева ответов)."""

    __tablename__ = "comments"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    parent_id: Optional[int] = Field(
        default=None,
        foreign_key="comments.id",  # self-FK
        index=True,
    )

    author_id: int = Field(foreign_key="users.id", index=True)  # Автор
    article_id: int = Field(foreign_key="articles.id", index=True)  # Статья

    message: str = Field(max_length=5000)  # Текст комментария

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Когда создан
    deleted_at: Optional[datetime] = Field(default=None, index=True)  # Soft delete

    # ===== Relationships =====
    author: Optional["User"] = Relationship(back_populates="comments")  # Автор
    article: Optional["Article"] = Relationship(back_populates="comments")  # Статья

    # Самоссылки для дерева
    parent: Optional["Comment"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Comment.id"},  # важно для self-relationship
    )
    children: List["Comment"] = Relationship(back_populates="parent")

    # Бизнес-правило:
    # Если parent_id указан, родительский комментарий должен относиться к той же статье.
    # Это лучше проверять на уровне эндпоинта/сервиса.