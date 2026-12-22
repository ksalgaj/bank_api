from typing import Iterator, Callable
import pytest
from sqlalchemy.engine import Engine, Connection

from src.main.api.generators.create_user_factory import CreateUserRequestFactory
from src.main.api.generators.credit_request_factory import CreditRequestFactory
from src.main.api.generators.deposit_account_factory import DepositAccountRequestFactory
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.credit_request_response import CreditRequestResponse
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.steps.admin_steps import AdminSteps
from src.main.api.steps.user_steps import UserSteps
from src.main.db.connections import create_db_engine
from src.main.db.steps.account_steps import AccountDbSteps
from src.main.db.steps.credit_steps import CreditDbSteps
from src.main.db.steps.transaction_steps import TransactionDbSteps
from src.main.db.steps.user_steps import UserDbSteps

# Фикстуры БД:
# Менеджер для работы с БД: создает Engine сессию
@pytest.fixture(scope="session")
def db_engine() -> Iterator[Engine]:
    engine = create_db_engine()
    try:
        yield engine
    finally:
        engine.dispose()

# Берет соединение из пула на тест
@pytest.fixture()
def db_connection(db_engine: Engine) -> Iterator[Connection]:
    with db_engine.connect() as connection:
        yield connection

@pytest.fixture
def user_db_steps(db_connection: Connection) -> UserDbSteps:
    return UserDbSteps(db_connection)

@pytest.fixture
def account_db_steps(db_connection: Connection) -> AccountDbSteps:
    return AccountDbSteps(db_connection)

@pytest.fixture
def transactions_db_steps(db_connection: Connection) -> TransactionDbSteps:
    return TransactionDbSteps(db_connection)

@pytest.fixture
def credit_db_steps(db_connection: Connection) -> CreditDbSteps:
    return CreditDbSteps(db_connection)


# Фикстуры пользователя с ролью ROLE_USER:
@pytest.fixture
def create_user() -> Iterator[Callable[[], CreateUserRequest]]:
    created_users = []

    def _create_user() -> CreateUserRequest:
        user_request = CreateUserRequestFactory.build(role="ROLE_USER")
        response = AdminSteps().valid_create_user(user_request)
        user_id = response.id
        created_users.append(user_id)

        return user_request

    yield _create_user

    for i in created_users:
        AdminSteps().delete_user(i)


# Фикстуры пользователя с ролью ROLE_CREDIT_SECRET:
@pytest.fixture
def create_credit_user() -> Iterator[CreateUserRequest]:
    user_request = CreateUserRequestFactory.build(role="ROLE_CREDIT_SECRET")

    response = AdminSteps().valid_create_user(user_request)

    yield user_request

    AdminSteps().delete_user(response.id)

@pytest.fixture
def create_credit_request(create_credit_user, create_account) -> tuple[CreateUserRequest, CreditRequestResponse]:
    account = create_account(create_credit_user)

    credit_request = CreditRequestFactory.build(accountId=account.id)

    response = UserSteps().credit_request(create_credit_user.username, create_credit_user.password, credit_request)

    return create_credit_user, response

@pytest.fixture
def create_credit_request_for_account() -> Callable[
    [CreateUserRequest, CreateAccountResponse, float | int],
    CreditRequestResponse
]:
    def _create_credit_request(user: CreateUserRequest, account: CreateAccountResponse, amount) -> CreditRequestResponse:
        credit_request = CreditRequestFactory.build(accountId=account.id, amount=amount)

        response = UserSteps().credit_request(user.username, user.password, credit_request)

        return response

    return _create_credit_request

# Общие фикстуры для пользователей:
@pytest.fixture
def create_account() -> Callable[[CreateUserRequest], CreateAccountResponse]:
    def _create_account(user: CreateUserRequest) -> CreateAccountResponse:
        response = UserSteps().create_user_account(user.username, user.password)
        return response

    return _create_account

@pytest.fixture
def deposit_account() -> Callable[
    [CreateUserRequest, int, int | float],
    DepositAccountResponse
]:
    def _deposit_account(user: CreateUserRequest, account_id: int, amount: int | float) -> DepositAccountResponse:

        deposit_request = DepositAccountRequestFactory.build(accountId=account_id, amount=amount)

        response = UserSteps().deposit_account(user.username, user.password, deposit_request)

        return response

    return _deposit_account

