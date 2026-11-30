"""Pruebas unitarias de la lógica del dashboard (no necesitan Supabase)."""

from datetime import date

import pandas as pd
import pytest

from src import logica

FILAS = [
    {"fecha": "2026-01-10", "producto": "Mouse", "categoria": "Electrónica", "region": "Norte", "cantidad": 2, "precio_unitario": 100},
    {"fecha": "2026-01-20", "producto": "Cafetera", "categoria": "Hogar", "region": "Sur", "cantidad": 1, "precio_unitario": 500},
    {"fecha": "2026-02-05", "producto": "Mouse", "categoria": "Electrónica", "region": "Sur", "cantidad": 3, "precio_unitario": 100},
    {"fecha": "2026-03-15", "producto": "Escritorio", "categoria": "Oficina", "region": "Norte", "cantidad": 1, "precio_unitario": "1000.50"},
]


@pytest.fixture
def df():
    return logica.a_dataframe(FILAS)


# ---------- a_dataframe ----------
def test_calcula_total(df):
    assert df["total"].tolist() == [200, 500, 300, 1000.50]


def test_convierte_tipos(df):
    assert pd.api.types.is_datetime64_any_dtype(df["fecha"])
    assert df["precio_unitario"].dtype == float  # "1000.50" (texto) -> float


def test_lista_vacia_devuelve_df_vacio():
    vacio = logica.a_dataframe([])
    assert vacio.empty
    assert "total" in vacio.columns


def test_falta_columna_lanza_error():
    with pytest.raises(ValueError, match="precio_unitario"):
        logica.a_dataframe([{k: v for k, v in FILAS[0].items() if k != "precio_unitario"}])


# ---------- filtrar ----------
def test_sin_filtros_devuelve_todo(df):
    assert len(logica.filtrar(df)) == 4


def test_filtra_por_region(df):
    assert set(logica.filtrar(df, regiones=["Norte"])["region"]) == {"Norte"}


def test_filtra_por_fechas_inclusivo(df):
    r = logica.filtrar(df, desde=date(2026, 1, 20), hasta=date(2026, 2, 5))
    assert len(r) == 2  # incluye ambos extremos


def test_filtros_combinados(df):
    r = logica.filtrar(df, regiones=["Sur"], categorias=["Electrónica"])
    assert len(r) == 1 and r.iloc[0]["producto"] == "Mouse"


def test_filtro_sin_coincidencias(df):
    assert logica.filtrar(df, regiones=["Inexistente"]).empty


# ---------- kpis ----------
def test_kpis(df):
    k = logica.kpis(df)
    assert k == {"ingresos": 2000.50, "pedidos": 4, "unidades": 7, "ticket_promedio": 500.12}


def test_kpis_vacio_no_divide_entre_cero():
    k = logica.kpis(logica.a_dataframe([]))
    assert k == {"ingresos": 0.0, "pedidos": 0, "unidades": 0, "ticket_promedio": 0.0}


# ---------- agregaciones ----------
def test_ventas_por_mes(df):
    m = logica.ventas_por_mes(df)
    assert m["ingresos"].tolist() == [700, 300, 1000.50]
    assert m["mes"].is_monotonic_increasing


def test_ingresos_por_ordena_descendente(df):
    r = logica.ingresos_por(df, "categoria")
    assert r["categoria"].tolist() == ["Oficina", "Electrónica", "Hogar"]


def test_ingresos_por_columna_invalida(df):
    with pytest.raises(ValueError):
        logica.ingresos_por(df, "color")


@pytest.mark.parametrize("n, esperado", [(1, 1), (2, 2), (10, 3)])
def test_top_productos(df, n, esperado):
    assert len(logica.top_productos(df, n)) == esperado


def test_top_productos_n_invalido(df):
    with pytest.raises(ValueError):
        logica.top_productos(df, 0)
