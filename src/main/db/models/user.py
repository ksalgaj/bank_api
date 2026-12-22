from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String

from src.main.db.models.base import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50))
    password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))
    deleted_at: Mapped[datetime | None]

