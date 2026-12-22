from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory import Require

from src.main.api.models.deposit_account_request import DepositAccountRequest



class DepositAccountRequestFactory(ModelFactory[DepositAccountRequest]):
    accountId = Require()

    @classmethod
    def amount(cls) -> float:
        return float(cls.__random__.randint(1000, 9000))
