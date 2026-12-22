from string import ascii_letters, digits
from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory import Require

from src.main.api.models.create_user_request import CreateUserRequest



class CreateUserRequestFactory(ModelFactory[CreateUserRequest]):
    role = Require()

    @classmethod
    def username(cls) -> str:
        length = cls.__random__.randint(3, 15)
        first_letter = cls.__random__.choice(ascii_letters)
        renaming = cls.__random__.choices(ascii_letters + digits, k=length-1)

        return first_letter + "".join(renaming)


    @classmethod
    def password(cls) -> str:
        return cls.__faker__.password(
            length=cls.__random__.randint(8, 16),
            upper_case=True,
            lower_case=True,
            digits=True,
            special_chars=True
        )

