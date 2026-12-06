import os
import shutil
import socket
import time
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_for_routes(process: Popen, port: int, log: Path) -> None:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Java server exited with code {process.returncode}")
        if f"Server is running on http://localhost:{port}" in log.read_text(
            encoding="utf-8", errors="replace"
        ):
            return
        time.sleep(0.1)
    raise RuntimeError(f"Java server did not start on port {port}")


def _stop_server(process: Popen) -> None:
    if process.poll() is not None:
        return
    try:
        process.communicate("stop\n", timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.communicate(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.communicate()


@pytest.fixture(scope="module")
def server_url(tmp_path_factory):
    external_url = os.getenv("SERVER_URL")
    if external_url:
        yield external_url
        return

    java = shutil.which("java")
    if java is None:
        pytest.fail("Install a JDK to run the bundled Java server")
    jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
    work_dir = tmp_path_factory.mktemp("java-server")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    log = work_dir / "server.log"
    with log.open("w", encoding="utf-8") as output:
        with Popen(
            [java, "-jar", str(jar), str(port)],
            cwd=work_dir,
            stdin=PIPE,
            stdout=output,
            stderr=output,
            text=True,
        ) as process:
            try:
                _wait_for_routes(process, port, log)
                yield f"http://127.0.0.1:{port}"
            except RuntimeError as error:
                pytest.fail(f"{error}\n{log.read_text(encoding='utf-8')}")
            finally:
                _stop_server(process)


class TestServerClientSystem:
    def test_client_register_success(self, server_url):
        client = Client(server_url, None)
        login = f"reg_{uuid4().hex}"

        account = client.register(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        client.logout(account)

    def test_client_login_success(self, server_url):
        client = Client(server_url, None)
        login = f"relog_{uuid4().hex}"
        account = client.register(login, "somePassword")
        client.logout(account)

        account = client.login(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        client.logout(account)

    def test_client_transactions(self, server_url):
        client = Client(server_url, None)
        account = client.register(f"funds_{uuid4().hex}", "somePassword")
        assert account is not None

        try:
            assert client.get_balance(account) == 0.0
            assert client.deposit(account, 12.5) == 12.5
            assert client.withdraw(account, 2.5) == 10.0
            assert client.get_balance(account) == 10.0
        finally:
            client.logout(account)
