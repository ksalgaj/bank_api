from typing import Callable

import pytest
import allure

from src.main.api.constansts.error_messages import ErrorMessages
from src.main.api.generators.deposit_account_factory import DepositAccountRequestFactory
from src.main.api.generators.transfer_account_factory import TransferAccountRequestFactory
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.steps.user_steps import UserSteps
from src.main.db.steps.account_steps import AccountDbSteps
from src.main.db.steps.transaction_steps import TransactionDbSteps


@pytest.mark.api
@allure.feature("Переводы между счетами")
class TestAccountTransfer:

    @pytest.mark.parametrize(
        "transfer_amount",
        [
            500,
            1000,
            10000
        ]
    )
    @allure.title("Успешный перевод денежных средств между счетами")
    def test_account_transfer_success_between_different_users(
        self,
        create_user: Callable[[], CreateUserRequest],
        create_account: Callable[[CreateUserRequest], CreateAccountResponse],
        deposit_account: Callable[[CreateUserRequest, int, int | float], DepositAccountResponse],
        account_db_steps: AccountDbSteps,
        transactions_db_steps: TransactionDbSteps,
        transfer_amount:int
    ):

        from_user = create_user()
        from_account = create_account(from_user)

        to_user = create_user()
        to_account = create_account(to_user)

        to_amount, first_amount, second_amount = (
            DepositAccountRequestFactory.generate_transfer_amounts(transfer_amount))

        deposit_account(to_user, to_account.id, to_amount)
        deposit_account(from_user, from_account.id, first_amount)
        deposit_account(from_user, from_account.id, second_amount)

        from_balance_before = account_db_steps.get_balance(from_account.id)
        to_balance_before = account_db_steps.get_balance(to_account.id)

        transfer_request = TransferAccountRequestFactory.build(
            fromAccountId=from_account.id,
            toAccountId=to_account.id,
            amount=transfer_amount
        )

        account_transfer_response = UserSteps().transfer_account(
            from_user.username,
            from_user.password,
            transfer_request
        )

        expected_from_balance = from_balance_before - transfer_amount
        expected_to_balance = to_balance_before + transfer_amount

        assert account_transfer_response.fromAccountIdBalance == expected_from_balance, f"Ожидали expected_from_balance: {expected_from_balance}, пришел {account_transfer_response.fromAccountIdBalance}"

        from_account_transactions = UserSteps().account_transactions(
            from_user.username,
            from_user.password,
            account_id=from_account.id
        )
        to_account_transactions = UserSteps().account_transactions(
            to_user.username,
            to_user.password,
            account_id=to_account.id
        )

        assert expected_from_balance == from_account_transactions.balance, f"Ожидали expected_from_balance: {expected_from_balance}, пришел {from_account_transactions.balance}"
        assert expected_to_balance == to_account_transactions.balance, f"Ожидали expected_to_balance: {expected_to_balance}, пришел {to_account_transactions.balance}"

        from_balance_db = account_db_steps.get_balance(from_account.id)
        to_balance_db = account_db_steps.get_balance(to_account.id)

        assert from_balance_db == expected_from_balance, f"Ожидали expected_from_balance в БД: {expected_from_balance}, пришел {from_balance_db}"
        assert to_balance_db == expected_to_balance, f"Ожидали expected_to_balance в БД: {expected_to_balance}, пришел {to_balance_db}"

        transaction = transactions_db_steps.get_transaction(from_account.id, to_account.id)

        assert transaction is not None, "Транзакция не найдена в БД"
        assert transaction["from_account_id"] == from_account.id
        assert transaction["to_account_id"] == to_account.id
        assert transaction["amount"] == transfer_request.amount
        assert transaction["transaction_type"] == "transfer"


    @allure.title("Перевод с невалидной суммой: {transfer_amount}")
    @pytest.mark.parametrize(
        "transfer_amount",
        [
            499,
            10001
        ]
    )
    def test_account_transfer_with_invalid_amount(
        self,
        create_user: Callable[[], CreateUserRequest],
        create_account: Callable[[CreateUserRequest], CreateAccountResponse],
        deposit_account: Callable[
            [CreateUserRequest, int, int | float],
            DepositAccountResponse
        ],
        account_db_steps: AccountDbSteps,
        transfer_amount: int
    ):
        from_user = create_user()
        from_account = create_account(from_user)

        to_user = create_user()
        to_account = create_account(to_user)

        from_amount = DepositAccountRequestFactory.amount()
        to_amount = DepositAccountRequestFactory.amount()

        deposit_account(from_user, from_account.id, amount=from_amount)
        deposit_account(to_user, to_account.id, amount=to_amount)

        from_balance_before = account_db_steps.get_balance(from_account.id)
        to_balance_before = account_db_steps.get_balance(to_account.id)

        transfer_request = TransferAccountRequestFactory.build(fromAccountId=from_account.id, toAccountId=to_account.id, amount=transfer_amount)

        response = UserSteps().invalid_transfer_account(from_user.username, from_user.password, transfer_request)

        assert response.json()["error"] == ErrorMessages.INVALID_TRANSFER_ACCOUNT, f"Ожидали ошибку: {ErrorMessages.INVALID_TRANSFER_ACCOUNT}, пришла {response.json()["error"]}"

        from_balance_after = account_db_steps.get_balance(from_account.id)
        to_balance_after = account_db_steps.get_balance(to_account.id)

        assert from_balance_before == from_balance_after, f"Баланс отправителя изменился после невалидного перевода! До: {from_balance_before}, после: {from_balance_after}"
        assert to_balance_before == to_balance_after, f"Баланс получателя изменился после невалидного перевода! До: {to_balance_before}, после: {to_balance_after}"

    @allure.title("Успешный перевод между собственными счетами пользователя")
    def test_account_transfer_between_own_accounts(
        self,
        create_user: Callable[[], CreateUserRequest],
        create_account: Callable[[CreateUserRequest], CreateAccountResponse],
        deposit_account: Callable[
            [CreateUserRequest, int, int | float],
            DepositAccountResponse
        ],
        account_db_steps: AccountDbSteps,
        transactions_db_steps: TransactionDbSteps,
    ):
        user = create_user()

        from_account = create_account(user)
        to_account = create_account(user)

        transfer_amount = TransferAccountRequestFactory.own_accounts_transfer_amount()

        from_amount, to_amount = DepositAccountRequestFactory.generate_own_transfer_amounts(transfer_amount)

        deposit_account(user, from_account.id, amount=from_amount)
        deposit_account(user, to_account.id, amount=to_amount)

        from_balance_before = account_db_steps.get_balance(from_account.id)
        to_balance_before = account_db_steps.get_balance(to_account.id)

        transfer_request = TransferAccountRequestFactory.build(fromAccountId=from_account.id, toAccountId=to_account.id, amount=transfer_amount)

        account_transfer_response = UserSteps().transfer_account(user.username, user.password, transfer_request)

        expected_from_balance = from_balance_before - transfer_request.amount
        expected_to_balance = to_balance_before + transfer_request.amount

        assert account_transfer_response.fromAccountIdBalance == expected_from_balance, f"Ожидали expected_from_balance: {expected_from_balance}, пришел {account_transfer_response.fromAccountIdBalance}"

        from_account_transactions = UserSteps().account_transactions(user.username, user.password, account_id=from_account.id)
        to_account_transactions = UserSteps().account_transactions(user.username, user.password, account_id=to_account.id)

        assert from_account_transactions.balance == expected_from_balance, f"Ожидали expected_from_balance: {expected_from_balance}, пришел {from_account_transactions.balance}"
        assert to_account_transactions.balance, f"Ожидали expected_to_balance: {expected_to_balance}, пришел {to_account_transactions.balance}"

        from_balance_db = account_db_steps.get_balance(from_account.id)
        to_balance_db = account_db_steps.get_balance(to_account.id)

        assert from_balance_db == expected_from_balance, f"Ожидали expected_from_balance в БД: {expected_from_balance}, пришел {from_balance_db}"
        assert to_balance_db == expected_to_balance, f"Ожидали expected_to_balance в БД: {expected_to_balance}, пришел {to_balance_db}"

        transaction = transactions_db_steps.get_transaction(from_account.id, to_account.id)

        assert transaction is not None, "Транзакция не найдена в БД"


    @allure.title("Запрет перевода денежных средств при недостаточном балансе отправителя")
    def test_account_transfer_insufficient_funds(
        self,
        create_user: Callable[[], CreateUserRequest],
        create_account: Callable[[CreateUserRequest], CreateAccountResponse],
        account_db_steps: AccountDbSteps
    ):
        from_user = create_user()
        from_account = create_account(from_user)

        to_user = create_user()
        to_account = create_account(to_user)

        from_balance_before = account_db_steps.get_balance(from_account.id)
        to_balance_before = account_db_steps.get_balance(to_account.id)

        transfer_request = TransferAccountRequestFactory.build(fromAccountId=from_account.id, toAccountId=to_account.id)

        response = UserSteps().invalid_transfer_insufficient_funds(from_user.username, from_user.password, transfer_request)

        assert ErrorMessages.TRANSFER_INSUFFICIENT_FUNDS in response.json()["error"], f"Ожидали ошибку: {ErrorMessages.TRANSFER_INSUFFICIENT_FUNDS}, пришла {response.json()["error"]}"

        from_balance_after = account_db_steps.get_balance(from_account.id)
        to_balance_after = account_db_steps.get_balance(to_account.id)

        assert from_balance_before == from_balance_after, f"Баланс отправителя изменился после невалидного перевода! До: {from_balance_before}, после: {from_balance_after}"
        assert to_balance_before == to_balance_after, f"Баланс получателя изменился после невалидного перевода! До: {to_balance_before}, после: {to_balance_after}"
