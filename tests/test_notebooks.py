"""Ejecuta de punta a punta los notebooks que NO requieren servicios (Kafka, Postgres, Grafana).

Requisitos: Java 17+ y las rutas del contenedor (/home/jovyan/datos, /home/jovyan/scripts,
/home/jovyan/work y /warehouse). En CI se crean con enlaces simbolicos; en local se corren
dentro del contenedor (ver docs/ACTUALIZACION_2027-1.md, seccion "Verificacion").

    uv run pytest -m notebooks
"""

import os
import shutil
from pathlib import Path

import pytest

nbformat = pytest.importorskip("nbformat")
nbclient = pytest.importorskip("nbclient")

RAIZ = Path(__file__).resolve().parents[1]

# Notebooks autocontenidos. Los de Kafka/Grafana (EA3 01, 03, 07 y la DEMO) necesitan
# el perfil "completo" de Docker y se verifican a mano.
NOTEBOOKS = [
    "EA1_fundamentos/01_introduccion_spark.ipynb",
    "EA1_fundamentos/02_rdds_basico.ipynb",
    "EA1_fundamentos/03_dataframes_intro.ipynb",
    "EA1_fundamentos/04_arquitecturas_bigdata.ipynb",
    "EA2_etl_batch/01_ingesta_datos.ipynb",
    "EA2_etl_batch/02_transformacion_limpieza.ipynb",
    "EA2_etl_batch/03_spark_sql.ipynb",
    "EA2_etl_batch/04_hive_metastore.ipynb",
    "EA2_etl_batch/05_machine_learning_spark.ipynb",
    "EA2_etl_batch/06_visualizacion_datos.ipynb",
    "EA2_etl_batch/07_lakehouse_delta.ipynb",
    "EA3_tiempo_real/02_ingesta_tiempo_real.ipynb",
    "EA3_tiempo_real/04_dashboard_tiempo_real.ipynb",
    "EA3_tiempo_real/05_streaming_sin_kafka.ipynb",
    "EA3_tiempo_real/06_watermarks_y_windows.ipynb",
    "extras/escala_mediana_duckdb_polars.ipynb",
    "extras/actividad_avistamientos.ipynb",
    "extras/actividad_cartas_magic.ipynb",
    "extras/actividad_netflix.ipynb",
    "extras/actividad_ventas.ipynb",
    "extras/actividad_vuelos.ipynb",
]

RUTAS_CONTENEDOR = ["/home/jovyan/datos", "/home/jovyan/scripts", "/warehouse"]


def _entorno_disponible():
    return shutil.which("java") is not None and all(
        os.path.isdir(r) for r in RUTAS_CONTENEDOR
    )


@pytest.mark.notebooks
@pytest.mark.skipif(
    not _entorno_disponible(),
    reason="faltan Java o las rutas /home/jovyan del contenedor",
)
@pytest.mark.parametrize("relativo", NOTEBOOKS)
def test_notebook_se_ejecuta(relativo, tmp_path):
    ruta = RAIZ / "notebooks" / relativo
    nb = nbformat.read(ruta, as_version=4)
    cliente = nbclient.NotebookClient(
        nb,
        timeout=900,
        kernel_name="python3",
        # Se ejecuta en un directorio temporal para no ensuciar el repo con salidas.
        resources={"metadata": {"path": str(tmp_path)}},
    )
    cliente.execute()
