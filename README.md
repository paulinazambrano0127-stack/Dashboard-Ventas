# 📊 Dashboard de Ventas — Python + Supabase + Streamlit

Dashboard web con inicio de sesión que muestra KPIs, tendencias y rankings de ventas.
Cada usuario ve **solo sus datos** gracias a Row Level Security (RLS) de PostgreSQL.

**🔗 Demo:** `https://TU-APP.streamlit.app` · usuario `demo@ejemplo.com` / `Demo12345!`

![Pruebas](https://github.com/TU-USUARIO/dashboard-ventas/actions/workflows/tests.yml/badge.svg)

## Tecnologías

| Capa | Herramienta |
|---|---|
| Base de datos | Supabase (PostgreSQL) |
| Autenticación | Supabase Auth (correo + contraseña) |
| Seguridad | Row Level Security (políticas por usuario) |
| Backend / lógica | Python 3.12, pandas |
| Frontend | Streamlit + Plotly |
| Pruebas | pytest (unitarias, mocks e integración de RLS) |
| CI | GitHub Actions |

## Funcionalidades

- Login con Supabase Auth.
- KPIs: ingresos, pedidos, unidades y ticket promedio.
- Gráficas: ingresos por mes, por categoría y por región. Top 5 productos.
- Filtros por región, categoría y periodo.
- Descarga de los datos filtrados en CSV.

## Estructura

```
app.py                  # Interfaz Streamlit
src/logica.py           # Cálculos (funciones puras, 100% probadas)
src/db.py               # Acceso a Supabase
sql/schema.sql          # Tabla + políticas RLS
scripts/seed.py         # Genera datos de ejemplo
tests/                  # pytest: lógica, mocks y pruebas de seguridad RLS
.github/workflows/      # CI: corre las pruebas en cada push
```

## Estrategia de pruebas (QA)

| Tipo | Archivo | Qué valida |
|---|---|---|
| Unitarias | `tests/test_logica.py` | Cálculos de KPIs, filtros, agregaciones, casos vacíos y entradas inválidas |
| Con mocks | `tests/test_db.py` | Que la capa de datos consulte la tabla correcta y maneje respuestas vacías |
| Integración / seguridad | `tests/test_rls_integracion.py` | Un usuario anónimo no ve datos; un usuario no puede ver ni insertar datos de otro |

```bash
pip install -r requirements-dev.txt
pytest -v
```

Las pruebas de integración se saltan solas si no defines las variables de Supabase.

---

# 🚀 Guía: ponerlo en marcha y publicarlo GRATIS

Necesitas 3 cuentas gratuitas: **GitHub**, **Supabase** y **Streamlit Community Cloud**.
Ninguna pide tarjeta de crédito para esto.

## 1. Supabase (base de datos)

1. Entra a <https://supabase.com> → **Start your project** → inicia sesión con GitHub.
2. **New project**: ponle nombre, genera una contraseña de base de datos (guárdala) y elige la región más cercana (p. ej. `East US`). Plan **Free**.
3. Ve a **SQL Editor** → **New query** → pega todo `sql/schema.sql` → **Run**.
4. Ve a **Authentication → Users → Add user → Create new user**:
   - correo `demo@ejemplo.com`, contraseña `Demo12345!`
   - marca **Auto Confirm User**.
5. (Opcional para QA) Crea un segundo usuario, p. ej. `otro@ejemplo.com`, para las pruebas de RLS.
6. Ve a **Project Settings → API** (o el botón **Connect**) y copia:
   - **Project URL**
   - la clave **pública** (`anon` / `publishable`). ⚠️ **Nunca** uses la `service_role` / `secret`.

## 2. Correr en tu computadora

```bash
git clone https://github.com/TU-USUARIO/dashboard-ventas.git
cd dashboard-ventas
python -m venv .venv
# Windows: .venv\Scripts\activate    |   Mac/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt

# Configura tus claves
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # en Windows: copy
# ...edita .streamlit/secrets.toml con tu URL y clave

python scripts/seed.py     # carga 600 ventas de ejemplo
streamlit run app.py       # abre http://localhost:8501
```

## 3. Subir a GitHub

1. En <https://github.com/new> crea un repositorio **público** llamado `dashboard-ventas` (sin README).
2. En la carpeta del proyecto:
   ```bash
   git init
   git add .
   git commit -m "Dashboard de ventas con Supabase y Streamlit"
   git branch -M main
   git remote add origin https://github.com/TU-USUARIO/dashboard-ventas.git
   git push -u origin main
   ```
3. Revisa que **`secrets.toml` NO aparezca** en GitHub (el `.gitignore` lo excluye).
4. En la pestaña **Actions** verás las pruebas corriendo en verde ✅.

## 4. Publicar en Streamlit Community Cloud

1. Entra a <https://share.streamlit.io> → inicia sesión con GitHub.
2. **Create app → Deploy a public app from GitHub**.
3. Repositorio: `TU-USUARIO/dashboard-ventas`, rama `main`, archivo `app.py`.
4. **Advanced settings → Secrets**: pega el contenido de tu `secrets.toml`.
5. Elige una URL bonita (p. ej. `ventas-tunombre`) → **Deploy**.
6. En unos minutos tendrás `https://ventas-tunombre.streamlit.app` 🎉

## 5. Mantenerlo vivo (planes gratuitos)

- **Streamlit** duerme la app tras horas sin visitas. Quien la abra verá un botón para despertarla (tarda ~30 s).
- **Supabase** pausa el proyecto tras **una semana** sin actividad y te avisa por correo. Se reactiva desde el panel.
- **Antes de una entrevista**: abre la app tú mismo un rato antes para que esté despierta.

## 6. Para tu CV / LinkedIn

> **Dashboard de Ventas** — Python, Supabase (PostgreSQL, Auth, RLS), Streamlit, pytest, GitHub Actions.
> Aplicación con autenticación y seguridad a nivel de fila; KPIs y gráficas interactivas;
> suite de pruebas unitarias, con mocks y de seguridad integrada en CI.
> Demo: ventas-tunombre.streamlit.app · Código: github.com/TU-USUARIO/dashboard-ventas
