from __future__ import annotations

# === Tags (теги) ===
# Теги также many-to-many с articles через link-таблицу tag_article

from datetime import datetime  # created_at
from typing import Optional, List  # типизация

from sqlalchemy import UniqueConstraint  # уникальность
from sqlmodel import SQLModel, Field, Relationship  # ORM


class TagArticle(SQLModel, table=True):
    """Link-таблица many-to-many между articles и tags"""

    __tablename__ = "tag_article"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    article_id: int = Field(foreign_key="articles.id", index=True)  # FK -> articles.id
    tag_id: int = Field(foreign_key="tags.id", index=True)  # FK -> tags.id

    # ORM-навигация
    article: Optional["Article"] = Relationship(back_populates="tag_links")
    tag: Optional["Tag"] = Relationship(back_populates="article_links")

    __table_args__ = (
        UniqueConstraint("article_id", "tag_id", name="uq_tag_article"),
    )


class Tag(SQLModel, table=True):
    """Тег статьи."""

    __tablename__ = "tags"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    name: str = Field(max_length=100, index=True)  # Название тега
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Когда создан
    user_id: int = Field(foreign_key="users.id", index=True)  # Кто создал тег

    # ===== Relationships =====
    creator: Optional["User"] = Relationship(back_populates="tags_created")

    # Link-таблица
    article_links: List[TagArticle] = Relationship(back_populates="tag")

    # Прямой доступ к статьям (many-to-many)
    articles: List["Article"] = Relationship(
        back_populates="tags",
        link_model=TagArticle,
    )

    __table_args__ = (
        UniqueConstraint("name", name="uq_tags_name"),
    )