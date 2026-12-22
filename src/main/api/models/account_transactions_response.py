from src.main.api.models.base_model import BaseModel


class TransactionResponse(BaseModel):
    transactionId: int
    type: str
    amount: float
    fromAccountId: int | None
    toAccountId: int | None
    createdAt: str


class AccountTransactionsResponse(BaseModel):
    id: int
    number: str
    balance: float
    transactions: list[TransactionResponse]

