from typing import Any

from sqlalchemy.engine import Connection

from src.main.reporting.attachments import attach_sql_details


class BaseDbSteps:

    def __init__(self, connection: Connection):
        self.connection = connection

    def fetch_one_value(self, query) -> Any:
        attach_sql_details(query)

        return self.connection.execute(query).scalar()

    def fetch_one_row(self, query) -> Any:
        attach_sql_details(query)

        return self.connection.execute(query).mappings().one_or_none()
