from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory import Require

from src.main.api.models.deposit_account_request import DepositAccountRequest



class DepositAccountRequestFactory(ModelFactory[DepositAccountRequest]):
    accountId = Require()

    @classmethod
    def amount(cls) -> float:
        return float(cls.__random__.randint(1000, 9000))

    @classmethod
    def generate_transfer_amounts(
        cls,
        transfer_amount: int
    ) -> tuple[float, float, float]:

        required_total = transfer_amount + 1

        to_amount = cls.__random__.randint(
            1000,
            min(9000, 17999 - required_total)
        )

        from_total = max(required_total, 2000)

        first_min = max(1000, from_total - 9000)
        first_max = min(9000, from_total - 1000)

        if first_min > first_max:
            raise ValueError("Невозможно сгенерировать суммы пополнения")

        first_amount = cls.__random__.randint(first_min, first_max)
        second_amount = from_total - first_amount

        return (
            float(to_amount),
            float(first_amount),
            float(second_amount)
        )

    @classmethod
    def generate_own_transfer_amounts(
        cls,
        transfer_amount: float
    ) -> tuple[float, float]:

        from_min = max(1000, int(transfer_amount) + 1)
        from_max = min(9000, int(17999 - transfer_amount))

        to_min = 1000
        to_max = min(9000, int(17999 - transfer_amount))

        if from_min > from_max or to_min > to_max:
            raise ValueError("Невозможно сгенерировать суммы для перевода")

        from_amount = cls.__random__.randint(from_min, from_max)
        to_amount = cls.__random__.randint(to_min, to_max)

        return float(from_amount), float(to_amount)

    @classmethod
    def generate_credit_repay_amount(
        cls,
        credit_amount: float
    ) -> float:

        min_amount = max(1000, int(credit_amount))
        max_amount = 9000

        if min_amount > max_amount:
            raise ValueError("Невозможно сгенерировать сумму пополнения")

        return float(cls.__random__.randint(min_amount, max_amount))