from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory import Require

from src.main.api.models.credit_request_request import CreditRequestRequest


class CreditRequestFactory(ModelFactory[CreditRequestRequest]):
    accountId = Require()

    @classmethod
    def amount(cls) -> float:
        return float(cls.__random__.randint(5000, 15000))


    @classmethod
    def termMonths(cls) -> int:
        return int(cls.__faker__.month())

    @classmethod
    def repayable_amount(cls) -> float:
        return float(cls.__random__.randint(5000, 9000))
