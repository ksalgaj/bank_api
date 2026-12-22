from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory import Require

from src.main.api.models.transfer_account_request import TransferAccountRequest


class TransferAccountRequestFactory(ModelFactory[TransferAccountRequest]):
    fromAccountId = Require()
    toAccountId = Require()

    @classmethod
    def amount(cls) -> float:
        return float(cls.__random__.randint(500, 10000))

    @classmethod
    def own_accounts_transfer_amount(cls) -> float:
        return float(cls.__random__.randint(5000, 8999))