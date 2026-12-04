"""Pruebas del generador de datasets batch sinteticos (ventas, cartas y avistamientos)."""

import generar_datos_batch as gen
import numpy as np


def _rng(k):
    return np.random.default_rng([gen.SEMILLA, k])


def test_ventas_mantienen_esquema_y_tamano():
    tiendas = gen.generar_tiendas(_rng(0))
    assert list(tiendas.columns) == ["Store", "Type", "Size"]
    assert len(tiendas) == gen.N_TIENDAS
    assert set(tiendas["Type"]) == {"A", "B", "C"}
    ventas = gen.generar_ventas(_rng(0), tiendas)
    assert list(ventas.columns) == ["Store", "Dept", "Date", "Weekly_Sales", "IsHoliday"]
    assert len(ventas) == gen.N_FILAS_VENTAS
    assert not ventas.duplicated(["Store", "Dept", "Date"]).any()
    assert (ventas["Weekly_Sales"] < 0).any(), "debe haber devoluciones para practicar limpieza"
    assert ventas["Date"].str.fullmatch(r"\d\d/\d\d/\d{4}").all()


def test_cartas_mantienen_esquema_y_nulos_didacticos():
    cartas = gen.generar_cartas(_rng(1))
    assert list(cartas.columns) == [
        "cardName", "cardCmc", "cardType", "creatureType", "powTough",
        "set", "setNum", "rarity", "language", "cardImage",
    ]  # fmt: skip
    assert len(cartas) == gen.N_CARTAS
    assert cartas["cardCmc"].isna().any() and cartas["creatureType"].isna().any()
    assert set(cartas["rarity"]) == {"Common", "Uncommon", "Rare", "Mythic Rare"}
    assert cartas["cardImage"].str.contains("ejemplo.invalid").all()  # sin enlaces a terceros


def test_avistamientos_mantienen_esquema():
    av = gen.generar_avistamientos(_rng(2))
    assert list(av.columns) == [
        "Date_time", "city", "state/province", "country", "UFO_shape",
        "length_of_encounter_seconds", "described_duration_of_encounter",
        "description", "date_documented", "latitude", "longitude",
    ]  # fmt: skip
    assert len(av) == gen.N_AVISTAMIENTOS
    assert av["Date_time"].isna().any() and av["UFO_shape"].isna().any()


def test_generacion_es_reproducible():
    a = gen.generar_cartas(_rng(1))
    b = gen.generar_cartas(_rng(1))
    assert a.equals(b)
