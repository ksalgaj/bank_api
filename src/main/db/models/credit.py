from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Double, Integer

from src.main.db.models.base import Base


class Credit(Base):
    __tablename__ = "credit"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("account_id"))
    amount:  Mapped[float] = mapped_column(Double)
    term_months: Mapped[int] = mapped_column(Integer)
    balance: Mapped[float] = mapped_column(Double)
    created_at: Mapped[datetime | None]
