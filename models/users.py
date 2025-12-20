from __future__ import annotations

# === Users (пользователи) ===

from datetime import datetime  # Дата/время (created_at)
from typing import Optional, List  # Optional/списки связей (relationship)

from sqlalchemy import UniqueConstraint  # Уникальные ограничения на уровне БД
from sqlmodel import SQLModel, Field, Relationship  # SQLModel: ORM + Pydantic


class User(SQLModel, table=True):
    __tablename__ = "users"  # Имя таблицы

    # --- PK ---
    id: Optional[int] = Field(default=None, primary_key=True)

    # --- Учётные данные ---
    login: str = Field(index=True, max_length=100)  # Логин пользователя (уникальный)
    email: str = Field(index=True, max_length=255)  # Email (уникальный)
    password_hash: str = Field(max_length=256)  # Хэш пароля

    # --- Одноразовый код (активный) ---
    code_id: Optional[int] = Field(
        default=None,
        foreign_key="codes.id",  # FK -> codes.id
        index=True,              # Частый фильтр
    )

    # --- Роль ---
    role: str = Field(default="user", max_length=20, index=True)

    # --- Профиль ---
    nickname: str = Field(max_length=100)  # Отображаемое имя
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Когда создан

    # =========================
    # Relationships (ORM-связи)
    # =========================

    # Активный одноразовый код (users.code_id -> codes.id).
    # На стороне Code это будет список users (формально 1:N),
    # но я добавил уникальность на users.code_id — тогда получится логическое 1:1.

    # Optional — потому что пользователь мог и не запрашивать код (не восстанавливал)
    code: Optional["Code"] = Relationship(back_populates="users")

    # Автор статей
    articles: List["Article"] = Relationship(back_populates="author")

    # Автор комментариев
    comments: List["Comment"] = Relationship(back_populates="author")

    # Теги, созданные пользователем
    tags_created: List["Tag"] = Relationship(back_populates="creator")

    # Категории новостей, созданные пользователем
    categories_created: List["CategoryNews"] = Relationship(back_populates="creator")

    # Оценки, поставленные пользователем
    ratings: List["Rating"] = Relationship(back_populates="user")

    # Баны, наложенные НА пользователя (Ban.user_id)
    bans_received: List["Ban"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"foreign_keys": "Ban.user_id"},
    )

    # Баны, наложенные ЭТИМ пользователем (как админ/модератор) (Ban.admin_id)
    bans_issued: List["Ban"] = Relationship(
        back_populates="admin",
        sa_relationship_kwargs={"foreign_keys": "Ban.admin_id"},
    )

    # =========================
    # Ограничения таблицы (БД)
    # =========================
    __table_args__ = (
        UniqueConstraint("login", name="uq_users_login"),      # login уникален
        UniqueConstraint("email", name="uq_users_email"),      # email уникален
        UniqueConstraint("code_id", name="uq_users_code_id"),  # один code не может быть активным у 2 юзеров
    )