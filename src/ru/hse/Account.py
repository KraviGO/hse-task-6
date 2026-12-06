from collections.abc import Callable

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse as Response


class Account:
    def __init__(self, login: str):
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def withdraw(self, amount: float) -> Response:
        return self._operate(
            lambda storage, session: storage.withdraw(self.login, session, amount),
            accepts_incorrect_session=True,
            accepts_no_money=True,
        )

    def deposit(self, amount: float) -> Response:
        return self._operate(
            lambda storage, session: storage.deposit(self.login, session, amount)
        )

    def get_balance(self) -> Response:
        return self._operate(
            lambda storage, session: storage.get_balance(self.login, session),
            accepts_incorrect_session=True,
        )

    def _operate(
        self,
        operation: Callable[[IAccountDataSource, int], Response],
        *,
        accepts_incorrect_session: bool = False,
        accepts_no_money: bool = False,
    ) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = operation(self.storage, self.active_session)
        return self._normalize_response(
            response, accepts_incorrect_session, accepts_no_money
        )

    @staticmethod
    def _normalize_response(
        response: Response, accepts_incorrect_session: bool, accepts_no_money: bool
    ) -> Response:
        match response.code:
            case Response.CONNECTION_ERROR:
                return Response.CONNECTION_ERROR_RESPONSE
            case Response.NOT_LOGGED:
                return Response.NOT_LOGGED_RESPONSE
            case Response.INCORRECT_SESSION if accepts_incorrect_session:
                return Response.INCORRECT_SESSION_RESPONSE
            case Response.UNDEFINED_ERROR:
                return response
            case Response.SUCCEED if isinstance(response.body, float):
                return Response(Response.SUCCEED, response.body)
            case Response.NO_MONEY if accepts_no_money and isinstance(
                response.body, float
            ):
                return Response(Response.NO_MONEY, response.body)
        return Response(Response.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource | None) -> None:
        self.storage = accounts_data
