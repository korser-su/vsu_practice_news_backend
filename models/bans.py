from __future__ import annotations

# === Bans (блокировки) ===

from datetime import datetime  # created_at / expired_at
from typing import Optional  # типизация

from sqlmodel import SQLModel, Field, Relationship  # ORM


class Ban(SQLModel, table=True):
    __tablename__ = "bans"  # Имя таблицы

    id: Optional[int] = Field(default=None, primary_key=True)  # PK

    # Кого забанили
    user_id: int = Field(foreign_key="users.id", index=True)  # FK -> users.id

    reason: str = Field(max_length=500)  # Причина бана

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)  # Когда выдан
    expired_at: datetime = Field(index=True)  # Когда истекает

    # Кто выдал бан (админ/модератор)
    admin_id: int = Field(foreign_key="users.id", index=True)  # FK -> users.id

    # ===== Relationships =====
    user: Optional["User"] = Relationship(
        back_populates="bans_received",
        sa_relationship_kwargs={"foreign_keys": "Ban.user_id"},
    )

    admin: Optional["User"] = Relationship(
        back_populates="bans_issued",
        sa_relationship_kwargs={"foreign_keys": "Ban.admin_id"},
    )