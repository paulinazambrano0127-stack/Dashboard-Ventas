"""Pruebas de integración contra Supabase real: verifican la seguridad (RLS).

Se saltan automáticamente si no existen las variables de entorno.
Para correrlas, crea un segundo usuario en Supabase y define:

    SUPABASE_URL, SUPABASE_KEY,
    DEMO_EMAIL, DEMO_PASSWORD,      # usuario A (tiene ventas)
    OTRO_EMAIL, OTRO_PASSWORD       # usuario B
"""

import os

import pytest

from src import db

VARS = ["SUPABASE_URL", "SUPABASE_KEY", "DEMO_EMAIL", "DEMO_PASSWORD", "OTRO_EMAIL", "OTRO_PASSWORD"]
pytestmark = pytest.mark.skipif(
    not all(os.getenv(v) for v in VARS), reason="Variables de Supabase no configuradas"
)


def _sesion(email_var, pass_var):
    c = db.crear_cliente(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    s = db.iniciar_sesion(c, os.environ[email_var], os.environ[pass_var])
    return c, s.user.id


def test_anonimo_no_ve_ventas():
    c = db.crear_cliente(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    assert db.obtener_ventas(c) == []


def test_usuario_solo_ve_sus_ventas():
    c, uid = _sesion("DEMO_EMAIL", "DEMO_PASSWORD")
    filas = c.table("ventas").select("user_id").limit(1000).execute().data
    assert filas, "El usuario demo debería tener ventas (corre scripts/seed.py)"
    assert {f["user_id"] for f in filas} == {uid}


def test_otro_usuario_no_ve_ventas_ajenas():
    c, uid_otro = _sesion("OTRO_EMAIL", "OTRO_PASSWORD")
    filas = c.table("ventas").select("user_id").execute().data
    assert all(f["user_id"] == uid_otro for f in filas)


def test_no_puede_insertar_a_nombre_de_otro():
    _, uid_demo = _sesion("DEMO_EMAIL", "DEMO_PASSWORD")
    c, _ = _sesion("OTRO_EMAIL", "OTRO_PASSWORD")
    with pytest.raises(Exception):
        c.table("ventas").insert({
            "user_id": uid_demo, "fecha": "2026-01-01", "producto": "X",
            "categoria": "X", "region": "X", "cantidad": 1, "precio_unitario": 1,
        }).execute()
