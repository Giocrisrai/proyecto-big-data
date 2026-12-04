"""Pruebas rapidas (sin Java) de la estructura del material: no ejecutan notebooks."""

import json
from pathlib import Path

import pytest
from test_notebooks import NOTEBOOKS

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "notebooks"

# Notebooks que necesitan el perfil "completo" (Kafka, Grafana) y por eso no corren en CI.
REQUIEREN_SERVICIOS = {
    "DEMO_servicios_vs_nube.ipynb",
    "EA3_tiempo_real/01_kafka_introduccion.ipynb",
    "EA3_tiempo_real/03_spark_structured_streaming.ipynb",
    "EA3_tiempo_real/07_observabilidad_grafana.ipynb",
}

TODOS = sorted(str(p.relative_to(CARPETA)) for p in CARPETA.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts)


def _cabecera(relativo):
    """Texto de las primeras celdas Markdown (algunos notebooks parten con un aviso de requisitos)."""
    nb = json.loads((CARPETA / relativo).read_text(encoding="utf-8"))
    return "".join("".join(c["source"]) for c in nb["cells"][:3] if c["cell_type"] == "markdown")


def test_cada_notebook_esta_en_ci_o_declarado_con_servicios():
    sin_clasificar = set(TODOS) - set(NOTEBOOKS) - REQUIEREN_SERVICIOS
    assert not sin_clasificar, f"agregar a tests/test_notebooks.py o a REQUIEREN_SERVICIOS: {sin_clasificar}"
    inexistentes = (set(NOTEBOOKS) | REQUIEREN_SERVICIOS) - set(TODOS)
    assert not inexistentes, f"listados pero no existen: {inexistentes}"


@pytest.mark.parametrize("relativo", [n for n in TODOS if n.startswith(("EA", "proyecto", "DEMO"))])
def test_notebooks_del_curso_declaran_actividad_del_programa(relativo):
    assert "Programa del curso" in _cabecera(relativo)


def test_notebooks_nuevos_sin_salidas_guardadas():
    # Los notebooks de 2027-1 se versionan limpios (algunos antiguos guardan salidas a proposito).
    nuevos = [n for n in TODOS if n.startswith(("EA1_fundamentos/00", "EA1_fundamentos/05", "EA1_fundamentos/06", "EA2_etl_batch/08",
                                                "EA2_etl_batch/09", "EA3_tiempo_real/08", "proyecto/"))]
    for relativo in nuevos:
        nb = json.loads((CARPETA / relativo).read_text(encoding="utf-8"))
        assert not any(c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code"), relativo


@pytest.mark.parametrize(
    "ruta",
    [
        "datos/api/usgs_sismos_muestra.json",
        "datos/tlc/muestra_yellow_tripdata_2024-01.parquet",
        "datos/tlc/taxi_zone_lookup.csv",
    ],
)
def test_muestras_sin_red_existen_y_son_pequenas(ruta):
    archivo = RAIZ / ruta
    assert archivo.exists()
    assert archivo.stat().st_size < 1_000_000, "las muestras versionadas deben ser pequenas"


def test_muestra_de_la_api_tiene_solapamiento_y_revision():
    muestra = json.loads((RAIZ / "datos/api/usgs_sismos_muestra.json").read_text())
    eventos = [(f["id"], f["properties"]["updated"]) for c in muestra["consultas"] for f in c["features"]]
    ids = [i for i, _ in eventos]
    assert len(ids) > len(set(ids)), "las consultas deben solaparse (duplicados)"
    assert len(set(eventos)) > len(set(ids)), "debe haber al menos un sismo revisado (mismo id, otro updated)"


def test_no_quedan_pdf_de_terceros_en_temas():
    assert not list((RAIZ / "docs/temas").glob("*.pdf"))
