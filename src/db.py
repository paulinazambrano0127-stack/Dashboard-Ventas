"""Supabase access layer. Every query goes through here so it can be mocked in tests."""

from __future__ import annotations

from supabase import Client, create_client

from src.metrics import ISSUE_COLUMNS, REQUIREMENT_COLUMNS


def create_db_client(url: str, key: str) -> Client:
    return create_client(url, key)


def sign_in(client: Client, email: str, password: str):
    """Return the Supabase Auth session, or raise if the credentials are rejected."""
    resp = client.auth.sign_in_with_password({"email": email, "password": password})
    return resp.session


def fetch_issues(client: Client, limit: int = 5000) -> list[dict]:
    """Work items of the signed-in user. Row Level Security filters by user_id."""
    resp = (client.table("issues").select(", ".join(ISSUE_COLUMNS))
            .order("issue_key").limit(limit).execute())
    return resp.data or []


def fetch_requirements(client: Client) -> list[dict]:
    resp = (client.table("requirements").select(", ".join(REQUIREMENT_COLUMNS))
            .order("req_id").execute())
    return resp.data or []
