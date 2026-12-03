"""Pruebas del generador de datos sinteticos (modo archivo; el modo Kafka no se prueba aqui)."""

import csv
import json
from datetime import datetime

import generar_datos_streaming as gen
import pytest

CAMPOS_COMUNES = {"id", "tipo_evento", "timestamp"}


@pytest.mark.parametrize("tipo", sorted(gen.GENERADORES))
def test_cada_generador_produce_evento_serializable(tipo):
    evento = gen.GENERADORES[tipo](1, calidad="alta", tendencia="estable")
    assert CAMPOS_COMUNES <= evento.keys()
    datetime.fromisoformat(evento["timestamp"])  # ISO 8601 valido
    json.dumps(evento)  # serializable para Kafka / JSONL


def test_transaccion_calidad_alta_es_consistente():
    for i in range(200):
        tx = gen.generar_transaccion(i, calidad="alta")
        assert tx["monto"] is not None and tx["producto"] is not None
        assert 1 <= tx["cantidad"] <= 5
        assert tx["total"] == tx["monto"] + tx["costo_envio"]


def test_iot_calidad_baja_introduce_anomalias():
    gen.random.seed(0)
    eventos = [gen.generar_iot(i, calidad="baja") for i in range(2000)]
    assert any(e["temperatura"] > 90 for e in eventos), (
        "deberia haber sensores 'danados'"
    )
    assert any(e["sensor_id"] is None for e in eventos), "deberia haber ids nulos"


def test_generar_timestamp_no_queda_congelado(monkeypatch):
    # Regresion: antes el valor por defecto datetime.now() se evaluaba al importar el modulo.
    fijo = datetime(2030, 1, 1, 12, 0, 0)

    class RelojFalso(datetime):
        @classmethod
        def now(cls, tz=None):
            return fijo

    monkeypatch.setattr(gen, "datetime", RelojFalso)
    assert gen.generar_timestamp() == fijo.isoformat()


@pytest.mark.parametrize("formato", ["jsonl", "csv"])
def test_escribir_a_archivo(tmp_path, formato):
    destino = tmp_path / f"tx.{formato}"
    gen.escribir_a_archivo("transacciones", 50, str(destino), formato, calidad="alta")
    if formato == "jsonl":
        filas = [json.loads(linea) for linea in destino.read_text().splitlines()]
    else:
        with destino.open(newline="") as f:
            filas = list(csv.DictReader(f))
    assert len(filas) == 50
    assert {f["id"] for f in filas} == {f"tx_{i:06d}" for i in range(1, 51)}


def test_modo_kafka_rechaza_tipos_no_compatibles():
    with pytest.raises(SystemExit):
        gen.enviar_a_kafka("social", velocidad=1, duracion=1, topic="x")
