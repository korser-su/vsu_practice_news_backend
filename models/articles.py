from __future__ import annotations

# === Articles (новости) ===

from datetime import datetime  # created_at/published_at/deleted_at
from typing import Optional, List  # типизация

from sqlmodel import SQLModel, Field, Relationship  # ORM

# Link-модели нужны как реальные классы (link_model=...)
from .categories import ArticleCategoryNews
from .tags import TagArticle


class Article(SQLModel, table=True):
    __tablename__ = "articles"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    user_id: int = Field(foreign_key="users.id", index=True)  # Автор

    title: str = Field(max_length=300, index=True)  # Заголовок
    description: str = Field(max_length=10_000)  # Текст/описание

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Дата создания

    published_at: Optional[datetime] = Field(default=None, index=True)  # Опубликована ли
    decline_reason: Optional[str] = Field(default=None, max_length=1000)  # Причина отклонения
    deleted_at: Optional[datetime] = Field(default=None, index=True)  # Soft delete

    # ===== Relationships =====
    author: Optional["User"] = Relationship(back_populates="articles")  # Автор (User)

    # Категории
    category_links: List[ArticleCategoryNews] = Relationship(back_populates="article")  # link-таблица
    categories: List["CategoryNews"] = Relationship(
        back_populates="articles",
        link_model=ArticleCategoryNews,
    )

    # Теги
    tag_links: List[TagArticle] = Relationship(back_populates="article")  # link-таблица
    tags: List["Tag"] = Relationship(
        back_populates="articles",
        link_model=TagArticle,
    )

    # Комментарии к статье
    comments: List["Comment"] = Relationship(back_populates="article")

    # Важно по бизнес-правилу:
    # По нашему ТЗ я не помню, но вроде статья должна иметь минимум 1 категорию.
    # На уровне модели это не гарантируется (без триггеров/сложных ограничений),
    # поэтому проверка будет делаться при создании/обновлении статьи в эндпоинте/сервисе