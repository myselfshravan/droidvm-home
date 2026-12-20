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


def test_terminal_endpoint_blocks_injection():
    client = TestClient(app)
    response = client.post(
        "/terminal", json={"command": "echo hi; id", "mode": "termux"}
    )
    body = response.json()
    assert body["success"] is False
    assert "not allowed" in body["error"]
