from __future__ import annotations

# === Categories (категории новостей) ===

from datetime import datetime  # created_at
from typing import Optional, List  # типизация

from sqlalchemy import UniqueConstraint  # уникальность пар/значений
from sqlmodel import SQLModel, Field, Relationship  # ORM


class ArticleCategoryNews(SQLModel, table=True):
    """
    Link-таблица many-to-many между articles и categories_news
    Таблица: article_categories_news.
    """

    __tablename__ = "article_categories_news"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    article_id: int = Field(foreign_key="articles.id", index=True)  # FK -> articles.id
    category_news_id: int = Field(foreign_key="categories_news.id", index=True)  # FK -> categories_news.id

    # Для удобной навигации (ORM)
    article: Optional["Article"] = Relationship(back_populates="category_links")
    category: Optional["CategoryNews"] = Relationship(back_populates="article_links")

    # Чтобы одну и ту же категорию нельзя было добавить к статье дважды
    __table_args__ = (
        UniqueConstraint("article_id", "category_news_id", name="uq_article_category_news"),
    )


class CategoryNews(SQLModel, table=True):
    """Категория новостей"""

    __tablename__ = "categories_news"

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    title: str = Field(max_length=200, index=True)  # Название категории
    description: Optional[str] = Field(default=None, max_length=1000)  # Описание
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Когда создана

    user_id: int = Field(foreign_key="users.id", index=True)  # Кто создал категорию

    # ===== Relationships =====
    creator: Optional["User"] = Relationship(back_populates="categories_created")

    # Link-таблица
    article_links: List[ArticleCategoryNews] = Relationship(back_populates="category")

    # Прямой доступ к статьям (many-to-many)
    articles: List["Article"] = Relationship(
        back_populates="categories",
        link_model=ArticleCategoryNews,
    )

    __table_args__ = (
        UniqueConstraint("title", name="uq_categories_news_title"),
    )