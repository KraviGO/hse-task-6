import os
import shutil
import socket
import time
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_for_server(
    process: Popen, log_path: Path, port: int, timeout_s: float = 12.0
) -> None:
    # The JAR prints this line after registering all routes.
    ready = f"Server is running on http://localhost:{port}"
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline and process.poll() is None:
        if ready in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
            return
        time.sleep(0.1)
    log = log_path.read_text(encoding="utf-8", errors="replace")
    raise RuntimeError(f"Java test server did not become ready on port {port}\n{log}")


@pytest.fixture(scope="module")
def server_for_tests(tmp_path_factory):
    server_url = os.getenv("SERVER_URL")
    if server_url:
        yield server_url
        return

    java = shutil.which("java")
    if java is None:
        pytest.fail("Install JDK 17 and make java available on PATH")

    project_root = Path(__file__).resolve().parents[4]
    jar_path = project_root / "server" / "HomeTask04Java.jar"
    work_dir = tmp_path_factory.mktemp("java-server")
    log_path = work_dir / "server.log"
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]

    with log_path.open("w", encoding="utf-8") as log:
        with Popen(
            [str(Path(java).resolve()), "-jar", str(jar_path), str(port)],
            cwd=work_dir,
            stdin=PIPE,
            stdout=log,
            stderr=log,
            text=True,
        ) as process:
            try:
                _wait_for_server(process, log_path, port)
                yield f"http://127.0.0.1:{port}"
            finally:
                command = "stop\n" if process.poll() is None else None
                try:
                    process.communicate(command, timeout=5)
                except TimeoutExpired:
                    process.kill()
                    process.communicate()


@pytest.fixture
def client(server_for_tests):
    return Client(server_for_tests, None)


class TestServerClientSystem:
    def test_client_register_success(self, client):
        login = f"register_{uuid4().hex}"

        account = client.register(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        client.logout(account)

    def test_client_login_success(self, client):
        login = f"relogin_{uuid4().hex}"
        account = client.register(login, "somePassword")
        client.logout(account)

        account = client.login(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        client.logout(account)

    def test_client_updates_balance_through_http(self, client):
        account = client.register(f"loginBalance_{uuid4().hex}", "somePassword")
        assert account is not None

        assert client.get_balance(account) == 0.0
        client.deposit(account, 25.0)
        assert client.get_balance(account) == 25.0
        client.withdraw(account, 10.0)
        assert client.get_balance(account) == 15.0
        client.logout(account)
