import allure
from requests import Response

from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.transfer_account_request import TransferAccountRequest
from src.main.api.requesters.crud_requester import CrudRequester
from src.main.api.requesters.endpoint import Endpoint
from src.main.api.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs

class UserSteps:

    @staticmethod
    @allure.step("Открыть банковский счет пользователю: {username}")
    def create_user_account(username: str, password: str) -> Response:
        response = ValidateCrudRequester(
            request_specs=RequestSpecs.authorization_headers(username, password),
            endpoint=Endpoint.ACCOUNT_CREATE,
            response_specs=ResponseSpecs.response_created
        ).post()

        return response


    @staticmethod
    @allure.step("Проверить запрет открытия банковского счета администратором")
    def invalid_create_user_account() -> Response:
        response = CrudRequester(
            request_specs=RequestSpecs.authorization_headers("admin", "123456"),
            endpoint=Endpoint.ACCOUNT_CREATE,
            response_specs=ResponseSpecs.response_forbidden
        ).post()

        return response


    @staticmethod
    def deposit_account(username: str, password:str, deposit_request: DepositAccountRequest) -> Response:
        with allure.step(
            f"Пополнить счет с ID пользователя: {deposit_request.accountId} на сумму {deposit_request.amount}"
        ):
            response = ValidateCrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.DEPOSIT_ACCOUNT,
                response_specs=ResponseSpecs.response_ok
            ).post(deposit_request)

            return response

    @staticmethod
    def invalid_deposit_account(username: str, password: str, deposit_request: DepositAccountRequest) -> Response:
        with allure.step(
            f"Попытаться пополнить счет с ID пользователя: {deposit_request.accountId} на сумму {deposit_request.amount}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.DEPOSIT_ACCOUNT,
                response_specs=ResponseSpecs.response_bad_request
            ).post(deposit_request)

            return response


    @staticmethod
    def transfer_account(username: str, password: str, transfer_request: TransferAccountRequest) -> Response:
        with allure.step(
            f"Перевести {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"
        ):
            response = ValidateCrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.TRANSFER_ACCOUNT,
                response_specs=ResponseSpecs.response_ok
            ).post(transfer_request)

            return response


    @staticmethod
    def invalid_transfer_account(username: str, password: str, transfer_request: TransferAccountRequest) -> Response:
        with allure.step(
                f"Попытаться перевести {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.TRANSFER_ACCOUNT,
                response_specs=ResponseSpecs.response_bad_request
            ).post(transfer_request)

            return response

    @staticmethod
    def invalid_transfer_insufficient_funds(username: str, password: str, transfer_request: TransferAccountRequest) -> Response:
        with allure.step(
            f"Попытаться перевести {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.TRANSFER_ACCOUNT,
                response_specs=ResponseSpecs.response_unprocessable_entity
            ).post(transfer_request)

            return response


    @staticmethod
    def credit_request(username: str, password: str, credit_request: CreditRequestRequest) -> Response:
        with allure.step(
            f"Оформить кредит ID пользователя {credit_request.accountId} на сумму {credit_request.amount} на срок {credit_request.termMonths} месяцев"
        ):
            response = ValidateCrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REQUEST,
                response_specs=ResponseSpecs.response_created
            ).post(credit_request)

            return response


    @staticmethod
    def invalid_role_credit_request(username: str, password: str, credit_request: CreditRequestRequest) -> Response:
        with allure.step(
                f"Проверить запрет оформления кредита для пользователя с ролью: ROLE_USER"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REQUEST,
                response_specs=ResponseSpecs.response_forbidden
            ).post(credit_request)

            return response


    @staticmethod
    def invalid_credit_amount_credit_request(username: str, password: str, credit_request: CreditRequestRequest) -> Response:
        with allure.step(
                f"Проверить отказ в оформлении кредита с некорректной суммой: {credit_request.amount}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REQUEST,
                response_specs=ResponseSpecs.response_bad_request
            ).post(credit_request)

            return response


    @staticmethod
    def credit_request_with_existing_active_credit(username: str, password: str, credit_request: CreditRequestRequest) -> Response:
        with allure.step(
                f"Оформить кредит на счёт пользователя {credit_request.accountId}, когда у него уже есть активный кредит"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REQUEST,
                response_specs=ResponseSpecs.response_not_found
            ).post(credit_request)

            return response


    @staticmethod
    def credit_repay(username: str, password: str, repay_request: CreditRepayRequest) -> Response:
        with allure.step(
            f"Погасить кредит ID: {repay_request.creditId} на сумму {repay_request.amount}"
        ):
            response = ValidateCrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REPAY,
                response_specs=ResponseSpecs.response_ok
            ).post(repay_request)

            return response


    @staticmethod
    def invalid_credit_repay_part(username: str, password: str, repay_request: CreditRepayRequest) -> Response:
        with allure.step(
            f"Проверить невозможность частичного погашения кредита ID: {repay_request.creditId} с суммой {repay_request.amount}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REPAY,
                response_specs=ResponseSpecs.response_unprocessable_entity
            ).post(repay_request)

            return response


    @staticmethod
    def invalid_double_credit_repay(username: str, password: str, double_repay_request: CreditRepayRequest) -> Response:
        with allure.step(
                f"Проверить невозможность повторного погашения кредита ID: {double_repay_request.creditId} с суммой {double_repay_request.amount}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers(username, password),
                endpoint=Endpoint.CREDIT_REPAY,
                response_specs=ResponseSpecs.response_conflict
            ).post(double_repay_request)

            return response


    @staticmethod
    @allure.step("Получить историю операций счёта ID пользователя: {account_id}")
    def account_transactions(username: str, password: str, account_id) -> Response:
        response = ValidateCrudRequester(
            request_specs=RequestSpecs.authorization_headers(username, password),
            endpoint=Endpoint.ACCOUNT_TRANSACTIONS,
            response_specs=ResponseSpecs.response_ok
        ).get(account_id)

        return response
