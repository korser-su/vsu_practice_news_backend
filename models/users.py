from datetime import datetime
from typing import Optional, List

from sqlmodel import Field, SQLModel, Relationship


class User(SQLModel, table=True):
    __tablename__ = 'user'

    id: Optional[int] = Field(primary_key=True) # Может быть UUID
    login: str
    password_hash: str # 256 символов
    email: str # 255 символов
    code_id: Optional[int] = Field(foreign_key='code.id')
    role: str # admin - суперпользователь, moderator - модератор, user - простой смертный
    nickname: str
    created_at: datetime

    codes: List['Code'] = Relationship(back_populates='user')
    bans: List['Ban'] = Relationship(back_populates='user')
