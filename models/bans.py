from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Ban(SQLModel, table=True):
    __tablename__ = 'bans'

    id: Optional[int] = Field(primary_key=True) # Может быть UUID
    user_id: Optional[int] = Field(foreign_key='User.id')
    reason: str
    created_at: datetime
    expires_at: Optional[datetime]
    admin_id: Optional[int] = Field(foreign_key='User.id')
