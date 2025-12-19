from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Code(SQLModel, table=True):
    __tablename__ = 'code'

    id: Optional[int] = Field(primary_key=True) # Может быть UUID
    hash: str
    created_at: datetime
    expires_at: datetime
    is_used: bool
