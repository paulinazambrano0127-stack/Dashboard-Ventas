"""Dashboard de Ventas — Streamlit + Supabase.

Ejecutar localmente:  streamlit run app.py
"""

import plotly.express as px
import streamlit as st

from src import db, logica

st.set_page_config(page_title="Dashboard de Ventas", page_icon="📊", layout="wide")

URL = st.secrets["SUPABASE_URL"]
KEY = st.secrets["SUPABASE_KEY"]
DEMO_EMAIL = st.secrets.get("DEMO_EMAIL", "")
DEMO_PASSWORD = st.secrets.get("DEMO_PASSWORD", "")


# ---------- Sesión ----------
# Un cliente por usuario (en session_state), nunca compartido entre visitantes.
if "cliente" not in st.session_state:
    st.session_state.cliente = db.crear_cliente(URL, KEY)
    st.session_state.usuario = None


def pantalla_login():
    st.title("📊 Dashboard de Ventas")
    st.caption("Python · Supabase (PostgreSQL + Auth + RLS) · Streamlit")

    if DEMO_EMAIL:
        st.info(f"**Cuenta demo** — correo: `{DEMO_EMAIL}` · contraseña: `{DEMO_PASSWORD}`")

    with st.form("login"):
        email = st.text_input("Correo", value=DEMO_EMAIL)
        password = st.text_input("Contraseña", type="password", value=DEMO_PASSWORD)
        entrar = st.form_submit_button("Entrar", type="primary")

    if entrar:
        try:
            sesion = db.iniciar_sesion(st.session_state.cliente, email, password)
            st.session_state.usuario = sesion.user.email
            st.rerun()
        except Exception as e:
            st.error(f"No se pudo iniciar sesión: {e}")


@st.cache_data(ttl=300, show_spinner="Cargando ventas…")
def cargar_ventas(_cliente, usuario: str):
    # 'usuario' forma parte de la llave de caché: cada usuario tiene su propia copia.
    return logica.a_dataframe(db.obtener_ventas(_cliente))


def pantalla_dashboard():
    cliente = st.session_state.cliente
    df = cargar_ventas(cliente, st.session_state.usuario)

    # ---------- Barra lateral ----------
    with st.sidebar:
        st.write(f"👤 {st.session_state.usuario}")
        if st.button("Cerrar sesión"):
            cliente.auth.sign_out()
            st.session_state.clear()
            st.cache_data.clear()
            st.rerun()

        st.header("Filtros")
        if df.empty:
            regiones = categorias = []
            desde = hasta = None
        else:
            regiones = st.multiselect("Región", sorted(df["region"].unique()))
            categorias = st.multiselect("Categoría", sorted(df["categoria"].unique()))
            fmin, fmax = df["fecha"].min().date(), df["fecha"].max().date()
            rango = st.date_input("Periodo", (fmin, fmax), min_value=fmin, max_value=fmax)
            desde, hasta = (rango if len(rango) == 2 else (rango[0], fmax))

    st.title("📊 Dashboard de Ventas")

    if df.empty:
        st.warning("Aún no hay ventas. Ejecuta `python scripts/seed.py` para cargar datos de ejemplo.")
        return

    datos = logica.filtrar(df, regiones, categorias, desde, hasta)
    k = logica.kpis(datos)

    # ---------- KPIs ----------
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ingresos", f"${k['ingresos']:,.2f}")
    c2.metric("Pedidos", f"{k['pedidos']:,}")
    c3.metric("Unidades", f"{k['unidades']:,}")
    c4.metric("Ticket promedio", f"${k['ticket_promedio']:,.2f}")

    if datos.empty:
        st.info("No hay ventas con esos filtros.")
        return

    # ---------- Gráficas ----------
    mensual = logica.ventas_por_mes(datos)
    st.plotly_chart(
        px.line(mensual, x="mes", y="ingresos", markers=True, title="Ingresos por mes")
        .update_layout(xaxis_title=None, yaxis_title="MXN"),
        width="stretch",
    )

    izq, der = st.columns(2)
    with izq:
        cat = logica.ingresos_por(datos, "categoria")
        st.plotly_chart(
            px.bar(cat, x="ingresos", y="categoria", orientation="h", title="Ingresos por categoría")
            .update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_title="MXN", yaxis_title=None),
            width="stretch",
        )
    with der:
        reg = logica.ingresos_por(datos, "region")
        st.plotly_chart(
            px.bar(reg, x="region", y="ingresos", title="Ingresos por región")
            .update_layout(xaxis_title=None, yaxis_title="MXN"),
            width="stretch",
        )

    st.subheader("Top 5 productos")
    st.dataframe(
        logica.top_productos(datos, 5),
        hide_index=True,
        width="stretch",
        column_config={"ingresos": st.column_config.NumberColumn("Ingresos", format="$%,.2f")},
    )

    with st.expander("Ver datos"):
        st.dataframe(datos, hide_index=True, width="stretch")
        st.download_button("Descargar CSV", datos.to_csv(index=False), "ventas.csv", "text/csv")


if st.session_state.usuario:
    pantalla_dashboard()
else:
    pantalla_login()
