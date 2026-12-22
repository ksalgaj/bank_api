from dataclasses import dataclass
from enum import Enum

from src.main.api.models.account_transactions_response import AccountTransactionsResponse
from src.main.api.models.base_model import BaseModel
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.credit_repay_response import CreditRepayResponse
from src.main.api.models.credit_request_response import CreditRequestResponse
from src.main.api.models.delete_user_response import DeleteUserResponse
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.models.transfer_account_response import TransferAccountResponse


@dataclass
class EndpointConfiguration:
    url: str
    response_model: type[BaseModel] | None = None

class Endpoint(EndpointConfiguration, Enum):
    ADMIN_CREATE_USER = ("/admin/create", CreateUserResponse)
    ACCOUNT_CREATE = ("/account/create", CreateAccountResponse)
    DEPOSIT_ACCOUNT = ("/account/deposit", DepositAccountResponse)
    TRANSFER_ACCOUNT = ("/account/transfer", TransferAccountResponse)
    CREDIT_REQUEST = ("/credit/request", CreditRequestResponse)
    CREDIT_REPAY = ("/credit/repay", CreditRepayResponse)
    ADMIN_DELETE_USER = ("/admin/users", DeleteUserResponse)
    ACCOUNT_TRANSACTIONS = ("/account/transactions", AccountTransactionsResponse)


