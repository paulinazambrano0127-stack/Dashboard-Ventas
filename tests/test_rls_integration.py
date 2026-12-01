"""Integration tests against a real Supabase project: data isolation (RLS).

Skipped automatically unless these environment variables are set:
    SUPABASE_URL, SUPABASE_KEY,
    DEMO_EMAIL, DEMO_PASSWORD     # user A (has demo data)
    OTHER_EMAIL, OTHER_PASSWORD   # user B
"""

import os

import pytest

from src import db

VARS = ["SUPABASE_URL", "SUPABASE_KEY", "DEMO_EMAIL", "DEMO_PASSWORD", "OTHER_EMAIL", "OTHER_PASSWORD"]
pytestmark = pytest.mark.skipif(not all(os.getenv(v) for v in VARS),
                                reason="Supabase credentials not configured")


def _session(email_var, password_var):
    client = db.create_db_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    session = db.sign_in(client, os.environ[email_var], os.environ[password_var])
    return client, session.user.id


def test_anonymous_user_sees_no_data():
    client = db.create_db_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    assert db.fetch_issues(client) == []


def test_ac_08_1_user_only_sees_own_issues():
    client, uid = _session("DEMO_EMAIL", "DEMO_PASSWORD")
    rows = client.table("issues").select("user_id").limit(1000).execute().data
    assert rows, "Demo user should have data (run sql/seed.sql)"
    assert {r["user_id"] for r in rows} == {uid}


def test_ac_08_1_other_user_cannot_see_demo_data():
    client, uid = _session("OTHER_EMAIL", "OTHER_PASSWORD")
    rows = client.table("issues").select("user_id").execute().data
    assert all(r["user_id"] == uid for r in rows)


def test_ac_08_2_cannot_insert_on_behalf_of_another_user():
    _, demo_uid = _session("DEMO_EMAIL", "DEMO_PASSWORD")
    client, _ = _session("OTHER_EMAIL", "OTHER_PASSWORD")
    with pytest.raises(Exception):
        client.table("issues").insert({
            "user_id": demo_uid, "issue_key": "HACK-1", "project": "X", "epic": "X",
            "summary": "X", "issue_type": "Story", "priority": "Low", "status": "Backlog",
            "created_date": "2026-01-01",
        }).execute()
