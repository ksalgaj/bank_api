from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey, Double

from src.main.db.models.base import Base



class Transaction(Base):
    __tablename__ = "transaction"

    id: Mapped[int] = mapped_column(primary_key=True)
    to_account_id: Mapped[int] = mapped_column(ForeignKey("to_account_id"))
    from_account_id: Mapped[int] = mapped_column(ForeignKey("from_account_id"))
    credit_id: Mapped[int] = mapped_column(ForeignKey("credit_id"))
    amount: Mapped[float] = mapped_column(Double)
    transaction_type: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime | None]





