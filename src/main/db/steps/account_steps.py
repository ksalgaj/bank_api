from sqlalchemy import select

from src.main.db.models.account import Account
from src.main.db.steps.base import BaseDbSteps


class AccountDbSteps(BaseDbSteps):
    def get_balance(self, account_id: float):
        query = select(Account.balance).where(Account.id == account_id)
        return self.fetch_one_value(query)

