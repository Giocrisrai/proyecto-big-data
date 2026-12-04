#!/usr/bin/env python3
"""
Generador de los datasets batch SINTETICOS del curso: ventas/tiendas, cartas coleccionables
y avistamientos.

Reemplazan a datos de terceros cuya licencia no permite redistribuirlos en un repositorio
publico (ver docs/DATOS_Y_LICENCIAS.md). Mantienen el mismo esquema, tamano y "trampas"
didacticas (nulos, tipos mezclados, ventas negativas, costes de mana como texto), pero TODOS
los valores son inventados: no representan tiendas, cartas ni testigos reales.

Uso (reproducible: la semilla fija el resultado byte a byte):
    python scripts/generar_datos_batch.py --salida datos
    python scripts/generar_datos_batch.py --salida datos --solo ventas
"""

import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEMILLA = 2027

N_TIENDAS = 45
N_DEPARTAMENTOS = 81
N_SEMANAS = 143
N_FILAS_VENTAS = 421_570
FECHA_INICIO = date(2010, 2, 5)  # viernes

N_CARTAS = 6_197
N_AVISTAMIENTOS = 30_000


# --------------------------------------------------------------------------- ventas
def _es_semana_festiva(viernes: date) -> bool:
    """Semana (lun-vie) que contiene Super Bowl, Dia del Trabajo, Accion de Gracias o Navidad."""
    ventanas = [(2, 8, 14), (9, 7, 13), (11, 22, 28), (12, 25, 31)]
    return any(viernes.month == m and d1 <= viernes.day <= d2 for m, d1, d2 in ventanas)


def generar_tiendas(rng: np.random.Generator) -> pd.DataFrame:
    """Tabla de tiendas: Store (1..45), Type (A/B/C) y Size (m2 ficticios)."""
    tipos = rng.permutation(["A"] * 22 + ["B"] * 17 + ["C"] * 6)
    rangos = {"A": (115_000, 220_000), "B": (34_000, 140_000), "C": (34_000, 42_000)}
    tamanos = [int(rng.integers(*rangos[t])) for t in tipos]
    return pd.DataFrame({"Store": range(1, N_TIENDAS + 1), "Type": tipos, "Size": tamanos})


def generar_ventas(rng: np.random.Generator, tiendas: pd.DataFrame) -> pd.DataFrame:
    """Ventas semanales por tienda y departamento: Store, Dept, Date (dd/mm/yyyy), Weekly_Sales, IsHoliday.

    Modelo: venta = escala(tienda) * escala(depto) * tendencia * estacionalidad * ruido lognormal.
    """
    fechas = [FECHA_INICIO + timedelta(weeks=i) for i in range(N_SEMANAS)]
    festiva = np.array([_es_semana_festiva(f) for f in fechas])
    estacion = np.array([1.0 + 0.55 * (f.month == 12) + 0.25 * (f.month == 11) for f in fechas])
    tendencia = 1.0 + 0.03 * np.arange(N_SEMANAS) / 52

    esc_tienda = (tiendas["Size"].to_numpy() / 130_000) ** 1.2 * rng.lognormal(0, 0.15, N_TIENDAS)
    esc_depto = rng.lognormal(8.6, 1.0, N_DEPARTAMENTOS + 1)

    # Cada par (tienda, depto) existe en un tramo contiguo de semanas; se ajusta a N_FILAS_VENTAS.
    pares = [(s, d) for s in range(1, N_TIENDAS + 1) for d in range(1, N_DEPARTAMENTOS + 1)]
    pares = [p for p in pares if rng.random() < 0.92]
    bloques = []
    for s, d in pares:
        largo = int(rng.choice([N_SEMANAS, N_SEMANAS, N_SEMANAS, rng.integers(20, N_SEMANAS)]))
        ini = int(rng.integers(0, N_SEMANAS - largo + 1))
        bloques.append((s, d, ini, largo))
    total = sum(b[3] for b in bloques)
    while total > N_FILAS_VENTAS:  # recorta pares enteros hasta quedar cerca
        s, d, ini, largo = bloques.pop(int(rng.integers(len(bloques))))
        total -= largo
    bloques.sort(key=lambda b: (b[0], b[1]))

    tiendas_col, deptos_col, semanas_col = [], [], []
    for s, d, ini, largo in bloques:
        tiendas_col.append(np.full(largo, s))
        deptos_col.append(np.full(largo, d))
        semanas_col.append(np.arange(ini, ini + largo))
    st = np.concatenate(tiendas_col)
    dp = np.concatenate(deptos_col)
    sm = np.concatenate(semanas_col)

    # Completa hasta el tamano exacto repitiendo semanas de pares nuevos si faltan filas.
    faltan = N_FILAS_VENTAS - len(st)
    if faltan > 0:
        s_ex, d_ex = pares[-1]
        usados = {(a, b) for a, b, _, _ in bloques}
        extra = [p for p in pares if p not in usados]
        i = 0
        while faltan > 0 and i < len(extra):
            s_ex, d_ex = extra[i]
            n = min(faltan, N_SEMANAS)
            st = np.append(st, np.full(n, s_ex))
            dp = np.append(dp, np.full(n, d_ex))
            sm = np.append(sm, np.arange(n))
            faltan -= n
            i += 1
    orden = np.lexsort((sm, dp, st))
    st, dp, sm = st[orden][:N_FILAS_VENTAS], dp[orden][:N_FILAS_VENTAS], sm[orden][:N_FILAS_VENTAS]

    n = len(st)
    base = esc_tienda[st - 1] * esc_depto[dp] * tendencia[sm] * estacion[sm]
    base = base * np.where(festiva[sm], rng.uniform(1.0, 1.25, n), 1.0)
    ventas = base * rng.lognormal(0, 0.25, n)
    # ~0.3 % de devoluciones: ventas negativas (trampa didactica de limpieza)
    neg = rng.random(n) < 0.003
    ventas = np.where(neg, -rng.uniform(1, 3000, n), ventas)

    fechas_txt = np.array([f.strftime("%d/%m/%Y") for f in fechas])
    return pd.DataFrame(
        {
            "Store": st.astype(int),
            "Dept": dp.astype(int),
            "Date": fechas_txt[sm],
            "Weekly_Sales": np.round(ventas, 2),
            "IsHoliday": festiva[sm],
        }
    )


# --------------------------------------------------------------------------- cartas
_SETS = [
    ("Reino de las Brasas", "RDB"), ("Mareas de Cristal", "MDC"), ("Bosque Susurrante", "BSU"),
    ("Cumbres Eternas", "CET"), ("Abismo Hueco", "AHU"), ("Legion de Hierro", "LDH"),
    ("Alba Dorada", "ADO"), ("Noche Sin Luna", "NSL"), ("Pacto de los Cuervos", "PDC"),
    ("Jardin del Ocaso", "JDO"), ("Forja Estelar", "FES"), ("Ruinas del Trueno", "RDT"),
    ("Valle de Niebla", "VDN"), ("Dunas Carmesi", "DCA"), ("Archipielago Perdido", "APE"),
    ("Torre del Alquimista", "TDA"), ("Costa Fantasma", "CFA"), ("Selva Ancestral", "SAN"),
    ("Cruzada Solar", "CSO"), ("Catacumbas Vivas", "CVI"), ("Tormenta Marcial", "TMA"),
    ("Pico Helado", "PHE"), ("Marisma Oscura", "MOS"), ("Ciudadela Alada", "CAL"),
    ("Volcan Dormido", "VDO"), ("Isla de Espejos", "IDE"), ("Frontera Salvaje", "FSA"),
]
_COLORES = ["W", "U", "B", "R", "G"]
_NOMBRES_A = ["Dragon", "Guardian", "Heraldo", "Centinela", "Hechicero", "Sombra", "Titan", "Oraculo",
              "Cazador", "Espectro", "Golem", "Vigia", "Bruja", "Caballero", "Serpiente", "Fenix"]
_NOMBRES_B = ["de la Aurora", "del Abismo", "de Cenizas", "del Bosque", "de Cristal", "de Hierro",
              "de la Tormenta", "del Ocaso", "Errante", "Antiguo", "Radiante", "Silencioso",
              "de las Brumas", "del Trueno", "Perdido", "Eterno"]
_TIPOS_NO_CRIATURA = ["Instant", "Sorcery", "Enchantment", "Artifact", "Land", "Planeswalker"]
_RAZAS = ["Human", "Elf", "Goblin", "Dragon", "Angel", "Zombie", "Elemental", "Beast", "Wizard",
          "Warrior", "Soldier", "Spirit", "Knight", "Merfolk", "Vampire"]


def generar_cartas(rng: np.random.Generator) -> pd.DataFrame:
    """Cartas de un juego FICTICIO con las columnas del dataset original del curso."""
    n = N_CARTAS
    tipos_pool = (
        ["Creature"] * 43 + ["Legendary Creature"] * 4 + ["Artifact Creature"] * 2
        + ["Instant"] * 15 + ["Sorcery"] * 11 + ["Enchantment"] * 8
        + ["Basic Land"] * 4 + ["Land"] * 3 + ["Artifact"] * 2 + ["Legendary Planeswalker"] * 2
    )
    tipo = rng.choice(tipos_pool, n)
    es_criatura = np.array(["Creature" in t for t in tipo])
    rareza = rng.choice(["Common", "Uncommon", "Rare", "Mythic Rare"], n, p=[0.43, 0.31, 0.20, 0.06])

    cmc = rng.choice([1, 2, 3, 4, 5, 6, 7, 8], n, p=[0.12, 0.25, 0.22, 0.17, 0.11, 0.07, 0.04, 0.02])
    cmc = np.where(rareza == "Mythic Rare", np.minimum(cmc + rng.integers(0, 3, n), 10), cmc)
    costes = []
    for c, t in zip(cmc, tipo, strict=True):
        if t in ("Basic Land", "Land"):
            costes.append(None)  # las tierras no tienen coste (nulos)
            continue
        col1 = _COLORES[rng.integers(5)]
        col2 = _COLORES[rng.integers(5)]
        generico = f"{{{c - 1}}} " if c > 1 else ""
        segundo = f" {{{col2}}}" if c >= 4 and rng.random() < 0.5 else ""
        costes.append(f"{generico}{{{col1}}}{segundo} ")

    nombres = [f"{_NOMBRES_A[rng.integers(16)]} {_NOMBRES_B[rng.integers(16)]}" for _ in range(n)]
    raza = [
        " ".join(rng.choice(_RAZAS, int(rng.integers(1, 3)), replace=False)) if c else None
        for c in es_criatura
    ]
    pow_tough = [
        f"{p}/{t}" if c else None
        for c, p, t in zip(es_criatura, rng.integers(0, 8, n), rng.integers(1, 8, n), strict=True)
    ]
    tipo_final = np.where(
        rng.random(n) < 0.04, [t + " " for t in tipo], tipo
    )  # ~4 % con espacio final (suciedad intencional)

    # Cada carta pertenece a un set; el numero de coleccionista es correlativo dentro del set.
    pesos = rng.dirichlet(np.ones(len(_SETS)) * 4)
    idx_set = np.sort(rng.choice(len(_SETS), n, p=pesos))
    contador: dict[int, int] = {}
    set_txt, set_num = [], []
    for i in idx_set:
        contador[i] = contador.get(i, 0) + 1
        nombre, codigo = _SETS[i]
        set_txt.append(f"{nombre} ({codigo})")
        set_num.append(f"#{contador[i]} ")
    return pd.DataFrame(
        {
            "cardName": nombres,
            "cardCmc": costes,
            "cardType": tipo_final,
            "creatureType": raza,
            "powTough": pow_tough,
            "set": set_txt,
            "setNum": set_num,
            "rarity": rareza,
            "language": "English",
            "cardImage": [f"https://ejemplo.invalid/cartas/{i:05d}.jpg" for i in range(n)],
        }
    )


# --------------------------------------------------------------------------- avistamientos
_FORMAS = ["light", "triangle", "circle", "fireball", "other", "unknown", "sphere", "disk",
           "oval", "formation", "cigar", "changing", "rectangle", "flash", "cylinder", "diamond"]
_PESOS_FORMA = np.array([20, 10, 9, 8, 7, 7, 6, 6, 4, 4, 3, 3, 2, 2, 2, 1], dtype=float)
_LUGARES = {  # pais: [(ciudad, estado/provincia, lat, lon)] ciudades reales como referencia geografica
    "us": [("seattle", "wa", 47.61, -122.33), ("phoenix", "az", 33.45, -112.07),
           ("los angeles", "ca", 34.05, -118.24), ("miami", "fl", 25.76, -80.19),
           ("houston", "tx", 29.76, -95.37), ("new york", "ny", 40.71, -74.01),
           ("chicago", "il", 41.88, -87.63), ("pittsburgh", "pa", 40.44, -80.0),
           ("portland", "or", 45.52, -122.68), ("denver", "co", 39.74, -104.99)],
    "ca": [("toronto", "on", 43.65, -79.38), ("vancouver", "bc", 49.28, -123.12)],
    "gb": [("london", None, 51.51, -0.13), ("manchester", None, 53.48, -2.24)],
    "au": [("sydney", "nsw", -33.87, 151.21), ("perth", "wa", -31.95, 115.86)],
}
_DESCRIPCIONES = [
    "Luz brillante moviendose en silencio sobre el horizonte.",
    "Objeto con luces que cambiaban de color, sin ruido.",
    "Tres luces en formacion triangular cruzaron el cielo.",
    "Esfera luminosa que se detuvo y luego acelero de golpe.",
    "Disco oscuro flotando sobre los arboles durante unos segundos.",
    "Destello intenso seguido de una luz que desaparecio.",
]
_DURACIONES = [(5, "5 seconds"), (30, "30 seconds"), (60, "1 minute"), (120, "2 minutes"),
               (300, "5 minutes"), (600, "10 minutes"), (1800, "30 minutes"), (3600, "1 hour")]


def generar_avistamientos(rng: np.random.Generator) -> pd.DataFrame:
    """Reportes FICTICIOS de avistamientos con las columnas del dataset original del curso."""
    n = N_AVISTAMIENTOS
    paises = rng.choice(list(_LUGARES), n, p=[0.80, 0.08, 0.07, 0.05])
    filas = [_LUGARES[p][rng.integers(len(_LUGARES[p]))] for p in paises]
    anios = np.clip(2014 - rng.exponential(9, n), 1960, 2014).astype(int)
    base = pd.to_datetime(
        {"year": anios, "month": rng.integers(1, 13, n), "day": rng.integers(1, 28, n)}
    )
    pesos_hora = np.array([2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 4, 7, 12, 14, 13, 9, 5], dtype=float)
    horas = rng.choice(24, n, p=pesos_hora / pesos_hora.sum())
    fecha = base + pd.to_timedelta(horas, unit="h") + pd.to_timedelta(rng.integers(0, 60, n), unit="m")
    fecha = fecha.where(rng.random(n) > 0.02)  # 2 % sin fecha (para practicar dropna)

    dur_idx = rng.integers(0, len(_DURACIONES), n)
    segundos = np.array([_DURACIONES[i][0] for i in dur_idx], dtype=float)
    segundos = np.where(rng.random(n) < 0.0005, segundos * 1e5, segundos)  # valores atipicos extremos
    forma = rng.choice(_FORMAS, n, p=_PESOS_FORMA / _PESOS_FORMA.sum())
    forma = np.where(rng.random(n) < 0.025, None, forma)

    documentado = (pd.to_datetime(fecha).fillna(pd.Timestamp("2000-01-01")) + pd.to_timedelta(rng.integers(1, 900, n), unit="D"))
    return pd.DataFrame(
        {
            "Date_time": fecha,
            "city": [f[0] for f in filas],
            "state/province": [f[1] if rng.random() > 0.07 else None for f in filas],
            "country": [p if rng.random() > 0.12 else None for p in paises],
            "UFO_shape": forma,
            "length_of_encounter_seconds": segundos,
            "described_duration_of_encounter": [_DURACIONES[i][1] for i in dur_idx],
            "description": [_DESCRIPCIONES[i] for i in rng.integers(0, len(_DESCRIPCIONES), n)],
            "date_documented": [f"{d.month}/{d.day}/{d.year}" for d in documentado],
            "latitude": np.round([f[2] + rng.normal(0, 0.3) for f in filas], 6),
            "longitude": np.round([f[3] + rng.normal(0, 0.3) for f in filas], 6),
        }
    )


# --------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", default="datos", help="carpeta de destino (por defecto: datos)")
    ap.add_argument("--solo", choices=["ventas", "cartas", "avistamientos"], help="genera solo un grupo")
    args = ap.parse_args()
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEMILLA)

    # Cada grupo usa su propio generador derivado: el resultado no depende de --solo.
    r_ventas, r_cartas, r_avist = (np.random.default_rng([SEMILLA, k]) for k in range(3))
    del rng
    if args.solo in (None, "ventas"):
        tiendas = generar_tiendas(r_ventas)
        tiendas.to_csv(salida / "stores.csv", index=False)
        generar_ventas(r_ventas, tiendas).to_csv(salida / "sales.csv", index=False)
    if args.solo in (None, "cartas"):
        generar_cartas(r_cartas).to_csv(salida / "cartas_magic.csv", index=False)
    if args.solo in (None, "avistamientos"):
        generar_avistamientos(r_avist).to_excel(
            salida / "ufo_sightings.xlsx", index=False, sheet_name="ufo_sighting_data"
        )


if __name__ == "__main__":
    main()
