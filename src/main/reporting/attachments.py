import allure
from requests import Response
from sqlalchemy import Select

def attach_http_details(response: Response):
    allure.attach(
        f"{response.request.method} {response.request.url}",
        name="HTTP-запрос",
        attachment_type=allure.attachment_type.TEXT
    )

    allure.attach(
        str(response.status_code),
        name="Статус-код ответа",
        attachment_type=allure.attachment_type.TEXT
    )


def attach_sql_details(query: Select):
    allure.attach(
        str(query),
        name="SQL-запрос",
        attachment_type=allure.attachment_type.TEXT
    )