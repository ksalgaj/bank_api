import pytest
import allure

from src.main.api.constansts.error_messages import ErrorMessages
from src.main.api.generators.deposit_account_factory import DepositAccountRequestFactory
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.steps.user_steps import UserSteps
from src.main.db.steps.account_steps import AccountDbSteps


@allure.feature("Пополнение банковского счета")
@pytest.mark.api
class TestDepositAccount:

    @allure.title("Успешное пополнение банковского счета")
    def test_deposit_account(self, create_user, create_account, account_db_steps: AccountDbSteps):
        user = create_user()
        account = create_account(user)

        deposit_request = DepositAccountRequestFactory.build(accountId=account.id)

        deposit_account_response = UserSteps().deposit_account(user.username, user.password, deposit_request)

        assert deposit_account_response.balance == deposit_request.amount, f"Ожидали balance: {deposit_request.amount}, пришел {deposit_account_response.balance}"

        assert account_db_steps.get_balance(account.id) == deposit_request.amount, f"Ожидали balance в БД: {deposit_request.amount}, пришел {account_db_steps.get_balance(account.id)}"


    @allure.title("Запрет пополнения счета с невалидной суммой: {amount}")
    @pytest.mark.parametrize(
        "amount",
        [
            999,
            9001
        ]
    )
    def test_deposit_account_invalid(self, amount, create_user, create_account):
        user = create_user()
        account = create_account(user)

        deposit_request = DepositAccountRequest(accountId=account.id, amount=amount)

        response = UserSteps().invalid_deposit_account(user.username, user.password, deposit_request)

        assert response.json()["error"] == ErrorMessages.INVALID_DEPOSIT_ACCOUNT, f"Ожидали ошибку: {ErrorMessages.INVALID_DEPOSIT_ACCOUNT}, пришла {response.json()["error"]}"
