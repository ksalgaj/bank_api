from enum import StrEnum


class ErrorMessages(StrEnum):
    #username
    USERNAME_TOO_SHORT = "Username must be at least 3 characters long"
    USERNAME_TOO_LONG = "Username cannot be longer than 15 characters"
    USERNAME_INVALID_CHARS = "Username can only contain Latin letters and numbers"

    #password
    PASSWORD_TOO_SHORT = "Password must be at least 8 characters long"
    PASSWORD_WITHOUT_UPPERCASE = "Password must contain at least one uppercase letter"
    PASSWORD_WITHOUT_LOWERCASE = "Password must contain at least one lowercase letter"
    PASSWORD_WITHOUT_SPECIAL_CHARACTER = "Password must contain at least one special character"

    #accounts
    ADMIN_CANNOT_CREATE_ACCOUNT = "Admins cannot create bank accounts"
    INVALID_DEPOSIT_ACCOUNT = "Amount must be between 1000 and 9000"
    INVALID_TRANSFER_ACCOUNT = "Amount must be between 500 and 10000"
    TRANSFER_INSUFFICIENT_FUNDS = "Insufficient funds."

    #credits
    CREDIT_AMOUNT_OUT_OF_RANGE = "Amount must be between 5000 and 15000"
    CREDIT_ROLE_REQUIRED_DETAIL = "Forbidden: ROLE_CREDIT access required"
    CREDIT_AMOUNT_NOT_ENOUGH = "The amount is not enough. Credit balance:"
    CREDIT_INSUFFICIENT_FUNDS = "Insufficient funds."
    CREDIT_ALREADY_BEEN_REPAID = "The credit has already been repaid"
    CREDIT_ONLY_INE_ACTIVE = 'Only one active credit allowed per user'
