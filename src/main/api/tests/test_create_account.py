from typing import Callable

import pytest
import allure

from src.main.api.constansts.error_messages import ErrorMessages
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.steps.user_steps import UserSteps
from src.main.db.steps.account_steps import AccountDbSteps


@pytest.mark.api
@allure.feature("Создание банковского счета")
class TestCreateAccount:

    @allure.title("Создание банковского счета с начальным балансом 0")
    def test_create_account(self, create_user: Callable[[], CreateUserRequest], account_db_steps: AccountDbSteps):
        user = create_user()

        create_account_response = UserSteps().create_user_account(user.username, user.password)

        assert create_account_response.balance == 0, f"Ожидали поле balance = 0, пришел {create_account_response.balance}"

        assert account_db_steps.get_balance(create_account_response.id) == 0, f"Ожидали поле balance в БД = 0, пришел {account_db_steps.get_balance(create_account_response.id)}"

    @allure.title("Запрет создания банковского счета с невалидным токеном")
    def test_create_account_invalid_token(self):

        response = UserSteps().invalid_create_user_account()

        assert response.json()["error"] == ErrorMessages.ADMIN_CANNOT_CREATE_ACCOUNT, f"Ожидали error: {ErrorMessages.ADMIN_CANNOT_CREATE_ACCOUNT}, получили {response.json()["error"]}"

