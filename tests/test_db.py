"""Data-access tests with a mocked Supabase client (no network)."""

from unittest.mock import MagicMock

from src import db


def _client_returning(data):
    client = MagicMock()
    query = client.table.return_value.select.return_value.order.return_value
    query.limit.return_value.execute.return_value = MagicMock(data=data)
    query.execute.return_value = MagicMock(data=data)
    return client


def test_fetch_issues_queries_issues_table():
    client = _client_returning([{"issue_key": "CP-1"}])
    assert db.fetch_issues(client) == [{"issue_key": "CP-1"}]
    client.table.assert_called_once_with("issues")


def test_fetch_requirements_queries_requirements_table():
    client = _client_returning([{"req_id": "REQ-001"}])
    assert db.fetch_requirements(client) == [{"req_id": "REQ-001"}]
    client.table.assert_called_once_with("requirements")


def test_empty_response_returns_empty_list():
    assert db.fetch_issues(_client_returning(None)) == []


def test_ac_09_1_sign_in_sends_credentials():
    client = MagicMock()
    db.sign_in(client, "a@b.com", "secret")
    client.auth.sign_in_with_password.assert_called_once_with({"email": "a@b.com", "password": "secret"})
