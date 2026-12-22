import allure

from src.main.api.requesters.crud_requester import CrudRequester
from src.main.api.requesters.endpoint import Endpoint
from src.main.api.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs


class AdminSteps:

    @staticmethod
    def valid_create_user(user_request):
        with allure.step(
                f"Создать пользователя с именем: {user_request.username}"
        ):
            response = ValidateCrudRequester(
                request_specs=RequestSpecs.authorization_headers("admin", "123456"),
                endpoint=Endpoint.ADMIN_CREATE_USER,
                response_specs=ResponseSpecs.response_ok
            ).post(user_request)

            return response

    @staticmethod
    def invalid_create_user(user_request):
        with allure.step(
                f"Попытаться создать пользователя с некорректным именем: {user_request.username}"
        ):
            response = CrudRequester(
                request_specs=RequestSpecs.authorization_headers("admin", "123456"),
                endpoint=Endpoint.ADMIN_CREATE_USER,
                response_specs=ResponseSpecs.response_bad_request
            ).post(user_request)

            return response

    @staticmethod
    @allure.step("Удалить пользователя с ID {user_id}")
    def delete_user(user_id: int):
        response = CrudRequester(
            request_specs=RequestSpecs.authorization_headers("admin", "123456"),
            endpoint=Endpoint.ADMIN_DELETE_USER,
            response_specs=ResponseSpecs.response_ok
        ).delete(user_id)

        return response