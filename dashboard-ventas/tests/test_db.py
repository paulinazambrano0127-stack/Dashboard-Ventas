"""Pruebas de la capa de datos con un cliente simulado (mock), sin red."""

from unittest.mock import MagicMock

from src import db


def _cliente_con_respuesta(data):
    cliente = MagicMock()
    consulta = cliente.table.return_value.select.return_value.order.return_value.limit.return_value
    consulta.execute.return_value = MagicMock(data=data)
    return cliente


def test_obtener_ventas_consulta_tabla_correcta():
    cliente = _cliente_con_respuesta([{"producto": "Mouse"}])
    assert db.obtener_ventas(cliente) == [{"producto": "Mouse"}]
    cliente.table.assert_called_once_with("ventas")


def test_obtener_ventas_respuesta_vacia():
    assert db.obtener_ventas(_cliente_con_respuesta(None)) == []


def test_iniciar_sesion_envia_credenciales():
    cliente = MagicMock()
    db.iniciar_sesion(cliente, "a@b.com", "secreta")
    cliente.auth.sign_in_with_password.assert_called_once_with({"email": "a@b.com", "password": "secreta"})
