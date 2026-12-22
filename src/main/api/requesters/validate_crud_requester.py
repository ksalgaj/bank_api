from src.main.api.models.base_model import BaseModel
from src.main.api.requesters.crud_requester import CrudRequester


class ValidateCrudRequester(CrudRequester):
    def post(self, model: BaseModel | None = None):
        response = super().post(model)

        if self.endpoint.response_model is None:
            return None

        return self.endpoint.response_model.model_validate_json(response.content)

    def get(self, params: int | None):
        response = super().get(params)

        if self.endpoint.response_model is None:
            return None

        return self.endpoint.response_model.model_validate_json(response.content)