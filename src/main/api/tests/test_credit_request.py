from typing import Callable

import pytest
import allure

from src.main.api.constansts.error_messages import ErrorMessages
from src.main.api.generators.credit_request_factory import CreditRequestFactory
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.steps.user_steps import UserSteps
from src.main.db.steps.credit_steps import CreditDbSteps


@allure.feature("Оформление кредита")
@pytest.mark.api
class TestCreditRequest:

    @allure.title("Успешное оформление кредита пользователем с необходимой ролью: ROLE_CREDIT_SECRET")
    @pytest.mark.parametrize(
        "credit_amount",
        [
            5000,
            7067,
            15000
        ]
    )
    def test_credit_request_success(self, create_credit_user: CreateUserRequest, create_account, credit_db_steps: CreditDbSteps, credit_amount):
        account = create_account(create_credit_user)

        credit_request = CreditRequestFactory.build(accountId=account.id, amount=credit_amount)

        credit_request_response = UserSteps().credit_request(create_credit_user.username, create_credit_user.password, credit_request)

        assert credit_request_response.balance == credit_request.amount, f"Ожидали balance: {credit_request.amount}, пришел {credit_request_response.balance}"
        assert credit_db_steps.get_credit_balance(credit_request_response.creditId) == -credit_request.amount, f"Ожидали balance в БД: {-credit_request.amount}, пришел: {credit_db_steps.get_credit_balance(credit_request_response.creditId)}"
        # balance в таблице приходит отрицательным, поэтому -


    @allure.title("Запрет оформления кредита пользователем без необходимой роли")
    def test_credit_request_with_invalid_role(self, create_user, create_account, credit_db_steps: CreditDbSteps):
        user = create_user()
        account = create_account(user)

        credit_request = CreditRequestFactory.build(accountId=account.id)

        response = UserSteps().invalid_role_credit_request(user.username, user.password, credit_request)

        assert response.json()["detail"] == ErrorMessages.CREDIT_ROLE_REQUIRED_DETAIL, f"Ожидали ошибку: {ErrorMessages.CREDIT_ROLE_REQUIRED_DETAIL}, пришла {response.json()["detail"]}"
        assert credit_db_steps.get_credit_count(account.id) == 0, f"Ожидали, что кредит не будет создан. Количество записей в БД: {credit_db_steps.get_credit_count(account.id)}"


    @allure.title("Запрет оформления кредита с невалидной суммой: {credit_amount}")
    @pytest.mark.parametrize(
        "credit_amount",
        [
            4999,
            15001
        ]
    )
    def test_credit_request_with_invalid_credit_amount(self, create_credit_user: CreateUserRequest, create_account: Callable[[CreateUserRequest], CreateAccountResponse], credit_db_steps: CreditDbSteps, credit_amount:int):
        account = create_account(create_credit_user)

        credit_request = CreditRequestFactory.build(accountId=account.id, amount=credit_amount)

        response = UserSteps().invalid_credit_amount_credit_request(create_credit_user.username, create_credit_user.password, credit_request)

        assert response.json()["error"] == ErrorMessages.CREDIT_AMOUNT_OUT_OF_RANGE, f"Ожидали ошибку: {ErrorMessages.CREDIT_AMOUNT_OUT_OF_RANGE}, пришла {response.json()["error"]}"
        assert credit_db_steps.get_credit_count(account.id) == 0, f"Ожидали, что кредит не будет создан. Количество записей в БД: {credit_db_steps.get_credit_count(account.id)}"


    @allure.title("Запрет оформления кредита на второй счёт пользователя")
    def test_credit_request_for_second_account(self, create_credit_user: CreateUserRequest, create_account: Callable[[CreateUserRequest], CreateAccountResponse], credit_db_steps: CreditDbSteps):
        user = create_credit_user

        first_account = create_account(user)
        second_account = create_account(user)

        first_credit_request = CreditRequestFactory.build(
            accountId=first_account.id
        )

        first_credit_request_response = UserSteps().credit_request(user.username, user.password, first_credit_request)

        second_credit_request = CreditRequestFactory.build(accountId=second_account.id)

        second_credit_request_response = UserSteps().credit_request_with_existing_active_credit(user.username, user.password, second_credit_request)

        assert second_credit_request_response.json()["error"] == ErrorMessages.CREDIT_ONLY_INE_ACTIVE, f"Ожидали ошибку: {ErrorMessages.CREDIT_ONLY_INE_ACTIVE}, пришла {second_credit_request_response.json()["error"]}"
        # Должен быть 403: Уже есть активный кредит на этот или другой счет / Нет прав взять кредит
        assert credit_db_steps.get_credit_count(first_account.id) == 1, f"Ожидали 1 кредит на первом счёте, найдено: {credit_db_steps.get_credit_count(first_account.id)}"
        assert credit_db_steps.get_credit_count(second_account.id) == 0, f"Ожидали 0 кредитов на втором счёте, найдено: {credit_db_steps.get_credit_count(second_account.id)}"

