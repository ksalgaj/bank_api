import pytest
import allure

from src.main.api.generators.create_user_factory import CreateUserRequestFactory
from src.main.api.steps.admin_steps import AdminSteps
from src.main.api.constansts.error_messages import ErrorMessages
from src.main.db.steps.user_steps import UserDbSteps


@allure.feature("Создание пользователей")
@pytest.mark.api
class TestCreateUser:

    @allure.title("Успешное создание пользователя с валидными данными")
    def test_create_user_valid(self, user_db_steps: UserDbSteps):
        user_request = CreateUserRequestFactory.build(role="ROLE_USER")

        create_user_response = AdminSteps().valid_create_user(user_request)

        assert create_user_response.username == user_request.username, f"Ожидали username: {user_request.username}, пришел {create_user_response.username}"

        assert user_db_steps.get_username(create_user_response.id) == user_request.username, f"Ожидали получить username: {user_request.username}, пришел {user_db_steps.get_username(create_user_response.id)}"


    @allure.title("Создание пользователя с невалидным username: {username}")
    @pytest.mark.parametrize(
        "username, expected_error",
        [
            ("Ma", ErrorMessages.USERNAME_TOO_SHORT),
            ("Max1234567890123", ErrorMessages.USERNAME_TOO_LONG),
            ("Макс", ErrorMessages.USERNAME_INVALID_CHARS),
            ("Max!", ErrorMessages.USERNAME_INVALID_CHARS)
        ]
    )
    def test_creat_user_invalid_name(self, username, expected_error):
        user_request = CreateUserRequestFactory.build(username=username, role="ROLE_USER")

        response = AdminSteps().invalid_create_user(user_request)

        assert response.json()["error"] == expected_error, f"Ожидали ошибку: {expected_error}, пришла: {response.json()["error"]}"


    @allure.title("Создание пользователя с невалидным password: {password}")
    @pytest.mark.parametrize(
        "password, expected_error",
        [
            ("Pas!123", ErrorMessages.PASSWORD_TOO_SHORT),
            ("pass!123", ErrorMessages.PASSWORD_WITHOUT_UPPERCASE),
            ("PASS!123", ErrorMessages.PASSWORD_WITHOUT_LOWERCASE),
            ("Password123", ErrorMessages.PASSWORD_WITHOUT_SPECIAL_CHARACTER)
        ]
    )
    def test_creat_user_invalid_password(self, password, expected_error):
        user_request = CreateUserRequestFactory.build(password=password, role="ROLE_USER")

        response = AdminSteps().invalid_create_user(user_request)

        assert response.json()["error"] == expected_error, f"Ожидали ошибку: {expected_error}, пришла: {response.json()["error"]}"

