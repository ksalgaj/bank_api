from sqlalchemy import select

from src.main.db.models.user import User
from src.main.db.steps.base import BaseDbSteps


class UserDbSteps(BaseDbSteps):
    def get_username(self, user_id: int) -> str:
        query = select(User.username).where(User.id == user_id)

        return self.fetch_one_value(query)

