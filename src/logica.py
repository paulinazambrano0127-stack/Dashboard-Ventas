"""Lógica del dashboard: funciones puras con pandas, fáciles de probar con pytest."""

from __future__ import annotations

from datetime import date

import pandas as pd

COLUMNAS = ["fecha", "producto", "categoria", "region", "cantidad", "precio_unitario"]


def a_dataframe(filas: list[dict]) -> pd.DataFrame:
    """Convierte la respuesta de Supabase en un DataFrame limpio con columna 'total'."""
    if not filas:
        df = pd.DataFrame(columns=COLUMNAS + ["total"])
        df["fecha"] = pd.to_datetime(df["fecha"])
        return df

    df = pd.DataFrame(filas)
    faltantes = set(COLUMNAS) - set(df.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas: {sorted(faltantes)}")

    df = df[COLUMNAS].copy()
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["cantidad"] = pd.to_numeric(df["cantidad"]).astype(int)
    df["precio_unitario"] = pd.to_numeric(df["precio_unitario"]).astype(float)
    df["total"] = df["cantidad"] * df["precio_unitario"]
    return df


def filtrar(
    df: pd.DataFrame,
    regiones: list[str] | None = None,
    categorias: list[str] | None = None,
    desde: date | None = None,
    hasta: date | None = None,
) -> pd.DataFrame:
    """Aplica filtros. Una lista vacía o None significa 'sin filtro'."""
    mask = pd.Series(True, index=df.index)
    if regiones:
        mask &= df["region"].isin(regiones)
    if categorias:
        mask &= df["categoria"].isin(categorias)
    if desde is not None:
        mask &= df["fecha"] >= pd.Timestamp(desde)
    if hasta is not None:
        mask &= df["fecha"] <= pd.Timestamp(hasta)
    return df[mask]


def kpis(df: pd.DataFrame) -> dict:
    """Indicadores principales. Con datos vacíos devuelve ceros (no divide entre cero)."""
    ingresos = float(df["total"].sum()) if not df.empty else 0.0
    pedidos = int(len(df))
    unidades = int(df["cantidad"].sum()) if not df.empty else 0
    ticket = ingresos / pedidos if pedidos else 0.0
    return {
        "ingresos": round(ingresos, 2),
        "pedidos": pedidos,
        "unidades": unidades,
        "ticket_promedio": round(ticket, 2),
    }


def ventas_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    """Ingresos agrupados por mes (columna 'mes' como primer día del mes)."""
    if df.empty:
        return pd.DataFrame({"mes": pd.Series(dtype="datetime64[ns]"), "ingresos": pd.Series(dtype=float)})
    out = (
        df.assign(mes=df["fecha"].dt.to_period("M").dt.to_timestamp())
        .groupby("mes", as_index=False)["total"]
        .sum()
        .rename(columns={"total": "ingresos"})
        .sort_values("mes")
    )
    return out.reset_index(drop=True)


def ingresos_por(df: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Ingresos por categoría, región, producto, etc., de mayor a menor."""
    if columna not in df.columns:
        raise ValueError(f"Columna desconocida: {columna}")
    if df.empty:
        return pd.DataFrame({columna: pd.Series(dtype=str), "ingresos": pd.Series(dtype=float)})
    return (
        df.groupby(columna, as_index=False)["total"]
        .sum()
        .rename(columns={"total": "ingresos"})
        .sort_values("ingresos", ascending=False)
        .reset_index(drop=True)
    )


def top_productos(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    if n <= 0:
        raise ValueError("n debe ser mayor que 0")
    return ingresos_por(df, "producto").head(n)
