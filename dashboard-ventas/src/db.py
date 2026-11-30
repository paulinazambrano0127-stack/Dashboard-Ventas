"""Acceso a Supabase. Toda consulta pasa por aquí para poder simularla en pruebas."""

from __future__ import annotations

from supabase import Client, create_client


def crear_cliente(url: str, key: str) -> Client:
    return create_client(url, key)


def iniciar_sesion(cliente: Client, email: str, password: str):
    """Devuelve la sesión de Supabase Auth o lanza una excepción si falla."""
    resp = cliente.auth.sign_in_with_password({"email": email, "password": password})
    return resp.session


def obtener_ventas(cliente: Client, limite: int = 5000) -> list[dict]:
    """Trae las ventas del usuario con sesión. RLS filtra automáticamente por user_id."""
    resp = (
        cliente.table("ventas")
        .select("fecha, producto, categoria, region, cantidad, precio_unitario")
        .order("fecha")
        .limit(limite)
        .execute()
    )
    return resp.data or []
