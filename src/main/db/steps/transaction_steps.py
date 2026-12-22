from sqlalchemy import select, and_, func

from src.main.db.models.transaction import Transaction
from src.main.db.steps.base import BaseDbSteps


class TransactionDbSteps(BaseDbSteps):

    def get_transaction(self, from_account: int, to_account: int):
        query = select(Transaction).where(and_(Transaction.to_account_id == to_account, Transaction.from_account_id == from_account))
        return self.fetch_one_row(query)

    def get_transaction_count(self, account_id: int) -> int:
        query = (
            select(func.count())
            .select_from(Transaction)
            .where(Transaction.to_account_id == account_id)
        )
        return self.fetch_one_value(query)