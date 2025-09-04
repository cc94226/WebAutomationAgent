import logging
import os
from typing import Any
from typing import Self

import psycopg
from dotenv import load_dotenv
from msal import ConfidentialClientApplication
from psycopg import Connection
from psycopg.abc import Params
from psycopg.abc import Query
from psycopg.rows import dict_row
from psycopg.sql import SQL
from psycopg.sql import Composed
from psycopg.sql import Identifier
from psycopg.sql import Placeholder

logger = logging.getLogger(__name__)
load_dotenv()


class DatabaseException(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class DatabaseConnectionException(DatabaseException):
    pass


class DatabaseQueryException(DatabaseException):
    pass


class DatabaseInvalidColumnsException(DatabaseException):
    pass


class DatabaseConnector:

    def __init__(self: Self) -> None:
        self._host = os.getenv("POSTGRES_HOST")
        self._connection: Connection | None = None

    def __enter__(self: Self) -> Self:
        if self._connection is None:
            self._connect()
        return self

    def __exit__(self: Self, exc_type, exc_val, exc_tb) -> None:
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.debug(f"Disconnected from the database: {self._host}")

    def execute_query(self: Self, query: Query, params: Params) -> list[dict[str, int | str | bool]] | None:
        with self._connection.cursor() as cursor:
            try:
                raw_query = query.as_string(context=cursor).strip().lower()
                logger.debug("Executing query: %s", raw_query)
                cursor.execute(query, params)

                if raw_query.startswith("select"):
                    results = cursor.fetchall()
                    return [dict(row) for row in results]
                else:
                    self._connection.commit()
                    return None
            except psycopg.Error as exception:
                logger.error(f"SQL executor error: {exception}")
                raise DatabaseQueryException("Cannot execute SQL query") from exception
            except Exception as exception:
                logger.error(f"An error occurred while executing SQL query: {exception}")
                raise DatabaseQueryException("Cannot execute SQL query") from exception

    def _connect(self: Self) -> None:
        try:
            self._connection = psycopg.connect(conninfo=self.connection_string(host=self._host), row_factory=dict_row)
            logger.debug(f"Connected to the database {self._host} with SSL mode enabled.")
        except psycopg.Error as exception:
            logger.error(f"An error occurred while connecting to the database: {exception}")
            raise DatabaseConnectionException(f"Cannot connect to PostgreSQL database: {self._host}") from exception
        except Exception as exception:
            logger.error(f"An error occurred while connecting to the database: {exception}")
            raise DatabaseConnectionException(f"Cannot connect to PostgreSQL database: {self._host}") from exception

    @classmethod
    def connection_string(cls, host: str) -> str:
        params = {
            "host": host,
            "user": os.getenv("SP_NAME"),
            "dbname": os.getenv("POSTGRES_DB"),
            "port": os.getenv("POSTGRES_PORT", "5432"),
            "sslmode": "require",
            "password": cls._get_access_token(),
        }
        return " ".join(f"{key}={value}" for key, value in params.items())

    @classmethod
    def _get_access_token(cls) -> str:
        client_id = os.getenv("SP_ID")
        client_secret = os.getenv("SP_SECRET")
        authority = f"https://login.microsoftonline.com/{os.getenv("TENANT_ID")}"
        scopes = [f"https://ossrdbms-aad.database.windows.net/.default"]

        client_app = ConfidentialClientApplication(
            client_id=client_id, client_credential=client_secret, authority=authority
        )

        result = client_app.acquire_token_for_client(scopes=scopes)
        try:
            return result["access_token"]
        except KeyError as exception:
            if result and "error" in result and "error_description" in result:
                logger.error(f"Could not obtain access token: {result['error_description']}")
                raise DatabaseConnectionException(
                    f"Could not obtain access token: {result['error_description']}"
                ) from exception
            logger.error("Could not obtain access token")
            raise DatabaseConnectionException("Could not obtain access token") from exception


class DatabaseExecutor:

    def select(
        self: Self, table: str, columns: list[str] | str = "*", where: str | None = None
    ) -> list[dict[str, int | str]]:
        if where:
            raw_query = "SELECT {columns} FROM {table} WHERE {where}"
            query = SQL(raw_query).format(
                columns=self._columns_clause(columns=columns), table=Identifier(table), where=SQL(where)
            )
        else:
            raw_query = "SELECT {columns} FROM {table}"
            query = SQL(raw_query).format(columns=self._columns_clause(columns=columns), table=Identifier(table))
        return self._execute_query(query)

    def insert(self: Self, table: str, data: dict[str, str]) -> None:
        raw_query = "INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        query = SQL(raw_query).format(
            table=Identifier(table),
            columns=self._columns_clause(columns=list(data.keys())),
            placeholders=SQL(", ").join(Placeholder() * len(data)),
        )
        self._execute_query(query, list(data.values()))

    def update(self: Self, table: str, data: dict[str, Any], where: str) -> None:
        raw_query = "UPDATE {table} SET {columns} WHERE {where}"
        query = SQL(raw_query).format(
            table=Identifier(table),
            columns=SQL(", ").join(SQL("{} = {}").format(Identifier(column), Placeholder()) for column in data.keys()),
            where=SQL(where),
        )
        self._execute_query(query, list(data.values()))

    def delete(self: Self, table: str, where: str) -> None:
        raw_query = "DELETE FROM {table} WHERE {where}"
        query = SQL(raw_query).format(table=Identifier(table), where=SQL(where))
        self._execute_query(query)

    def is_table_exists(self: Self, table: str) -> bool:
        raw_query = "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = {table})"
        query = SQL(raw_query).format(table=table)
        result = self._execute_query(query)
        return result[0]["exists"]

    @classmethod
    def _columns_clause(cls, columns: list[str] | str) -> Composed | Identifier:
        if isinstance(columns, list):
            names = [column.strip() for column in columns if column.strip()]
            if names:
                return SQL(", ").join(Identifier(name) for name in names)
            raise DatabaseInvalidColumnsException("Columns list is empty")
        if isinstance(columns, str):
            return Identifier(columns.strip())
        raise DatabaseInvalidColumnsException(f"Invalid columns type: {type(columns)}. Expected str or list[str]")

    @classmethod
    def _execute_query(cls, query: Query, params: Params | None = None) -> list[dict[str, int | str | bool]]:
        with DatabaseConnector() as connector:
            return connector.execute_query(query, params)
