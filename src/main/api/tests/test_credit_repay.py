import pytest
import allure

from src.main.api.constansts.error_messages import ErrorMessages
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.steps.user_steps import UserSteps
from src.main.db.steps.credit_steps import CreditDbSteps


@allure.feature("Погашение кредита")
@pytest.mark.api
class TestCreditRepay:

    @allure.title("Успешное полное погашение кредита")
    def test_credit_repay_success(self, create_credit_request: CreditRequestRequest, credit_db_steps: CreditDbSteps):
        user, credit = create_credit_request

        repay_request = CreditRepayRequest(creditId=credit.creditId, accountId=credit.id, amount=credit.amount)

        credit_repay_response = UserSteps().credit_repay(user.username, user.password, repay_request)

        assert credit_repay_response.amountDeposited == repay_request.amount, f"Ожидали amountDeposited: {repay_request.amount}, получили {credit_repay_response.amountDeposited}"
        assert credit_db_steps.get_credit_balance(credit.creditId) == 0, f"Ожидали balance в БД: 0, получили: {credit_db_steps.get_credit_balance(credit.creditId)}"


    @allure.title("Попытка погашения кредита с невалидной суммой: {amount}")
    @pytest.mark.parametrize(
        "amount, expected_error",
        [
            (15001, ErrorMessages.CREDIT_INSUFFICIENT_FUNDS),
            (4999, ErrorMessages.CREDIT_AMOUNT_NOT_ENOUGH)
        ]
    )
    def test_credit_repay_invalid(self, create_credit_request: CreditRequestRequest, amount, expected_error, credit_db_steps: CreditDbSteps):
        user, credit = create_credit_request

        balance_before = credit_db_steps.get_credit_balance(credit.creditId)

        repay_request = CreditRepayRequest(creditId=credit.creditId, accountId=credit.id, amount=amount)

        response = UserSteps().invalid_credit_repay_part(user.username, user.password, repay_request)

        assert expected_error in response.json()["error"], f"Ожидали error: {expected_error}, получили {response.json()["error"]}"

        balance_after = credit_db_steps.get_credit_balance(credit.creditId)

        assert balance_before == balance_after, f"Баланс кредита изменился после невалидного погашения! До: {balance_before}, после: {balance_after}"


    @allure.title("Запрет повторного погашения уже закрытого кредита")
    def test_credit_double_repay(self, create_credit_user: CreateUserRequest, create_account, deposit_account, create_credit_request_for_account, credit_db_steps: CreditDbSteps, transactions_db_steps):
        user = create_credit_user

        account = create_account(user)
        deposit_account(user, account.id, amount=9000)

        credit = create_credit_request_for_account(user, account, amount=5000)

        repay_request = CreditRepayRequest(creditId=credit.creditId, accountId=account.id, amount=credit.amount)

        first_repay_response = UserSteps().credit_repay(user.username, user.password, repay_request)

        assert first_repay_response.amountDeposited == repay_request.amount

        balance_before = credit_db_steps.get_credit_balance(credit.creditId)

        transactions_before = transactions_db_steps.get_transaction_count(account.id)

        response = UserSteps().invalid_double_credit_repay(user.username, user.password, repay_request)

        assert response.json()["error"] == ErrorMessages.CREDIT_ALREADY_BEEN_REPAID, f"Ожидали ошибку: {ErrorMessages.CREDIT_ALREADY_BEEN_REPAID}, получили: {response.json()["error"]}"
        # Должен быть 404 Кредит не найден, а не 409

        transactions_after = transactions_db_steps.get_transaction_count(account.id)

        assert transactions_before == transactions_after, f"Повторное погашение не должно создавать новую транзакцию"

        balance_after = credit_db_steps.get_credit_balance(credit.creditId)

        assert balance_before == balance_after, f"Баланс кредита изменился после повторного погашения! До: {balance_before}, после: {balance_after}"
