import requests

from src.main.api.models.login_user_request import LoginUserRequest

class RequestSpecs:

    @staticmethod
    def base_headers():
        return {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    @staticmethod
    def authorization_headers(username:str, password: str):
        login_user_request = LoginUserRequest(username = username, password = password)

        auth = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=login_user_request.model_dump(mode="json"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
        )

        if auth.status_code == 200:
            token = auth.json()["token"]
            headers = RequestSpecs().base_headers()
            headers["Authorization"] = f"Bearer {token}"
            return headers

        raise Exception("Failed login")
