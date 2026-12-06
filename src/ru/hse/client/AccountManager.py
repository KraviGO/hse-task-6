from collections import deque
from threading import Lock

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse as Response


class AccountManager:
    def __init__(
        self,
        serv: IAuthorizationSource | None,
        server_accounts_data: IAccountDataSource | None,
    ):
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def get_encoded_password(password: str | None = None) -> str | None:
        return f"encoded_{password}" if password else None

    def init(
        self,
        auth_source: IAuthorizationSource | None,
        data_source: IAccountDataSource | None,
    ) -> None:
        if hasattr(self, "server_auth_data"):
            raise OperationException(Response(Response.ALREADY_INITIATED))
        if not auth_source or not data_source:
            raise OperationException(Response(Response.NULL_ARGUMENT))
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def register(self, login: str | None, password: str | None) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self.register_exception(
                OperationException(Response(Response.NULL_ARGUMENT))
            )
            return None

        with self.accounts_lock:
            if login in self.active_accounts:
                self.register_exception(
                    OperationException(Response(Response.ALREADY_INITIATED))
                )
                return None

            return self._save_account(login, self.call_register(login, encoded))

    def login(self, login: str | None, password: str | None) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self.register_exception(
                OperationException(Response(Response.NULL_ARGUMENT))
            )
            return None

        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is not None:
                self.register_exception(
                    OperationException(
                        Response(Response.ALREADY_LOGGED, active_account.active_session)
                    )
                )
                return None

            return self._save_account(login, self.call_login(login, encoded))

    def _save_account(self, login: str, response: Response) -> Account | None:
        if response.code == Response.SUCCEED and isinstance(response.body, Account):
            self.active_accounts[login] = response.body
            return response.body

        self.register_exception(OperationException(response))
        return None

    def call_register(self, login: str, password: str) -> Response:
        response = self.server_auth_data.register(login, password)
        if response.code == Response.SUCCEED:
            return self._account_from_session(login, response)
        if response.code in (
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.ALREADY_LOGGED,
            Response.INCORRECT_RESPONSE,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def call_login(self, login: str, password: str) -> Response:
        response = self.server_auth_data.login(login, password)
        if response.code == Response.SUCCEED:
            return self._account_from_session(login, response)
        if response.code in (
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.NO_USER_INCORRECT_PASSWORD,
            Response.ALREADY_LOGGED,
            Response.INCORRECT_RESPONSE,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def _account_from_session(self, login: str, response: Response) -> Response:
        if not isinstance(response.body, int):
            return Response(Response.INCORRECT_RESPONSE, response)

        account = Account(login)
        account.active_session = response.body
        account.init_data_storage(self.server_accounts_data)
        return Response(Response.SUCCEED, account)

    def call_logout(self, account: Account) -> Response:
        session = account.get_active_session()
        if session is None:
            return Response(Response.NOT_LOGGED)

        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in (
            Response.SUCCEED,
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.NOT_LOGGED,
            Response.INCORRECT_SESSION,
            Response.INCORRECT_RESPONSE,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def logout(self, account: Account | None) -> bool:
        if account is None or not account.get_login():
            self.register_exception(
                OperationException(Response(Response.NULL_ARGUMENT))
            )
            return False

        login = account.get_login()
        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is None:
                self.register_exception(
                    OperationException(Response(Response.NOT_LOGGED))
                )
                return False
            response = self.call_logout(active_account)
            if response.code == Response.SUCCEED:
                del self.active_accounts[login]
                return True

        self.register_exception(OperationException(response))
        return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
