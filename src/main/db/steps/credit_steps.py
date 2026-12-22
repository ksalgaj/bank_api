from sqlalchemy import select, func

from src.main.db.models.credit import Credit
from src.main.db.steps.base import BaseDbSteps


class CreditDbSteps(BaseDbSteps):
    def get_credit_balance(self, credit_id: int):
        query = select(Credit.balance).where(Credit.id == credit_id)
        return self.fetch_one_value(query)

    def get_credit_count(self, account_id: int) -> int:
        query = (
            select(func.count())
            .select_from(Credit)
            .where(Credit.account_id == account_id)
        )
        return self.fetch_one_value(query)
