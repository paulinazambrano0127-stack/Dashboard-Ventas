"""Carga ventas de ejemplo en Supabase para el usuario demo.

Uso:
    python scripts/seed.py            # inserta 600 ventas de los últimos 12 meses
    python scripts/seed.py --n 1000   # otra cantidad
    python scripts/seed.py --borrar   # borra primero las ventas del usuario

Lee SUPABASE_URL, SUPABASE_KEY, DEMO_EMAIL y DEMO_PASSWORD de .streamlit/secrets.toml.
Inicia sesión como el usuario demo, así que RLS se respeta (no usa la service key).
"""

import argparse
import random
import sys
import tomllib
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import db  # noqa: E402

CATALOGO = {
    "Electrónica": [("Audífonos", 899), ("Teclado mecánico", 1499), ("Monitor 24\"", 3299), ("Mouse", 399)],
    "Hogar": [("Cafetera", 1199), ("Lámpara LED", 349), ("Juego de sartenes", 1599)],
    "Oficina": [("Silla ergonómica", 4299), ("Escritorio", 3899), ("Cuaderno", 79)],
    "Deportes": [("Tapete de yoga", 499), ("Mancuernas 5 kg", 699), ("Botella térmica", 299)],
}
REGIONES = ["Norte", "Centro", "Sur", "Occidente", "Bajío"]


def generar(n: int, seed: int = 42) -> list[dict]:
    rnd = random.Random(seed)
    hoy = date.today()
    filas = []
    for _ in range(n):
        categoria = rnd.choice(list(CATALOGO))
        producto, precio = rnd.choice(CATALOGO[categoria])
        filas.append({
            "fecha": (hoy - timedelta(days=rnd.randint(0, 364))).isoformat(),
            "producto": producto,
            "categoria": categoria,
            "region": rnd.choices(REGIONES, weights=[3, 5, 2, 3, 2])[0],
            "cantidad": rnd.randint(1, 5),
            "precio_unitario": round(precio * rnd.uniform(0.9, 1.1), 2),
        })
    return filas


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=600)
    p.add_argument("--borrar", action="store_true")
    args = p.parse_args()

    secrets = tomllib.loads(Path(".streamlit/secrets.toml").read_text(encoding="utf-8"))
    cliente = db.crear_cliente(secrets["SUPABASE_URL"], secrets["SUPABASE_KEY"])
    sesion = db.iniciar_sesion(cliente, secrets["DEMO_EMAIL"], secrets["DEMO_PASSWORD"])
    print(f"Sesión iniciada como {sesion.user.email}")

    if args.borrar:
        cliente.table("ventas").delete().eq("user_id", sesion.user.id).execute()
        print("Ventas anteriores borradas.")

    filas = generar(args.n)
    for i in range(0, len(filas), 500):  # en lotes
        cliente.table("ventas").insert(filas[i:i + 500]).execute()
    print(f"Insertadas {len(filas)} ventas ✅")


if __name__ == "__main__":
    main()
