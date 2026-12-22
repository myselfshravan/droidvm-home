"""Tests for the /terminal command sandbox."""

import pytest
from fastapi.testclient import TestClient

from droidvm_tools.server import app
from droidvm_tools.tools.terminal import execute_command, execute_termux_command


@pytest.mark.parametrize(
    "command",
    [
        "echo hi; uname -a",
        "echo hi && id",
        "ls | sh",
        "echo $(id)",
        "echo `id`",
        "echo pwned > /tmp/x",
        "cat < /etc/passwd",
        "echo a\nid",
    ],
)
def test_shell_operators_cannot_chain_commands(command):
    result = execute_termux_command(command)
    assert result["exit_code"] == 1
    assert "not allowed" in result["error"]


def test_non_whitelisted_command_is_rejected():
    result = execute_termux_command("python3 -c 'print(1)'")
    assert result["exit_code"] == 1
    assert result["error"] == "Command not whitelisted: python3"


def test_blocked_command_as_argument_is_rejected():
    result = execute_termux_command("which rm")
    assert result["exit_code"] == 1
    assert "Blocked pattern" in result["error"]


def test_blocked_words_inside_arguments_are_allowed():
    # "results" contains "su" and "address" contains "dd": must not be blocked.
    result = execute_termux_command("echo results address")
    assert result["exit_code"] == 0
    assert result["output"] == ["results address"]


def test_quoted_arguments_are_preserved():
    result = execute_termux_command("echo 'hello   world'")
    assert result["output"] == ["hello   world"]


def test_typescript_mode_is_canned():
    result = execute_command("whoami", mode="typescript")
    assert result["exit_code"] == 0
    assert result["mode"] == "typescript"
    assert "DroidVM" in result["output"][0]


def test_terminal_endpoint_rejects_bad_mode():
    client = TestClient(app)
    response = client.post("/terminal", json={"command": "ls", "mode": "bash"})
    assert response.status_code == 400
    assert response.json()["success"] is False


TOKEN = "test-token"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DROIDVM_API_TOKEN", TOKEN)
    return TestClient(app)


def run_termux(client, command, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token is not None else {}
    return client.post(
        "/terminal", json={"command": command, "mode": "termux"}, headers=headers
    )


@pytest.mark.parametrize("token", [None, "", "wrong", "t\u00f6ken".encode()])
def test_termux_mode_rejects_missing_or_wrong_token(client, token):
    if isinstance(token, bytes):
        response = client.post(
            "/terminal",
            json={"command": "echo hi", "mode": "termux"},
            headers={"Authorization": b"Bearer " + token},
        )
    else:
        response = run_termux(client, "echo hi", token)
    assert response.status_code == 401
    assert "data" not in response.json()


def test_termux_mode_is_disabled_without_a_configured_token(monkeypatch):
    monkeypatch.setenv("DROIDVM_API_TOKEN", "")
    response = run_termux(TestClient(app), "echo hi", "")
    assert response.status_code == 503


def test_termux_mode_runs_with_the_right_token(client):
    response = run_termux(client, "echo hi", TOKEN)
    assert response.status_code == 200
    assert response.json()["data"]["output"] == ["hi"]


def test_typescript_mode_needs_no_token(client):
    response = client.post("/terminal", json={"command": "whoami", "mode": "typescript"})
    assert response.status_code == 200


def test_terminal_endpoint_blocks_injection(client):
    body = run_termux(client, "echo hi; id", TOKEN).json()
    assert body["success"] is False
    assert "not allowed" in body["error"]
