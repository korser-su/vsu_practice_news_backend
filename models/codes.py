from __future__ import annotations

# === Codes (одноразовые коды) ===

from datetime import datetime  # created_at / expired_at
from typing import Optional, List  # типизация

from sqlmodel import SQLModel, Field, Relationship  # ORM


class Code(SQLModel, table=True):
    __tablename__ = "codes"  # Имя таблицы

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    hash: str = Field(max_length=255, index=True)  # Хэш кода
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Когда создан
    expired_at: datetime = Field(index=True)  # Когда истекает
    is_used: bool = Field(default=False, index=True)  # Использован или нет

    # Обратная сторона связи: users.code_id -> codes.id
    # Формально 1:N, но в users.py мы делаем UniqueConstraint(code_id), т.е. логическое 1:1
    users: List["User"] = Relationship(back_populates="code")