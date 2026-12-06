from unittest.mock import patch

from ru.hse.client.ApiClient import ApiClient


def test_ping_passes_valid_host_as_a_separate_argument():
    client = ApiClient("http://127.0.0.1")
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value="/usr/bin/ping"),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        run.return_value.returncode = 0

        assert client.ping("127.0.0.1", retry_count=1)
        run.assert_called_once_with(
            ["/usr/bin/ping", "-c", "1", "127.0.0.1"],
            check=False,
            timeout=5,
            capture_output=True,
        )


def test_ping_rejects_host_starting_with_a_hyphen():
    client = ApiClient("http://127.0.0.1")
    with patch("ru.hse.client.ApiClient.subprocess.run") as run:
        assert client.ping("-invalid", retry_count=1) is False
        run.assert_not_called()
