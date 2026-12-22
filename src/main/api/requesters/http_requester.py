from typing import Callable

from src.main.api.requesters.endpoint import Endpoint


class HttpRequester: # шаблон

    def __init__(self, request_specs: dict[str, str], endpoint: Endpoint, response_specs: Callable):
        self.request_specs = request_specs
        self.endpoint = endpoint
        self.response_specs = response_specs