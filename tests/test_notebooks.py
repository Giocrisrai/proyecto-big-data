"""Ejecuta de punta a punta los notebooks que NO requieren servicios (Kafka, Postgres, Grafana).

Requisitos: Java 17+ y las rutas del contenedor (/home/jovyan/datos, /home/jovyan/scripts,
/home/jovyan/work y /warehouse). En CI se crean con enlaces simbolicos; en local se corren
dentro del contenedor (ver docs/ACTUALIZACION_2027-1.md, seccion "Verificacion").

    uv run pytest -m notebooks
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("nbclient")

RAIZ = Path(__file__).resolve().parents[1]

# Notebooks autocontenidos. Los de Kafka/Grafana (EA3 01, 03, 07 y la DEMO) necesitan
# el perfil "completo" de Docker y se verifican a mano. EA3-08 usa Kafka solo si lo encuentra.
NOTEBOOKS = [
    "EA1_fundamentos/00_que_es_big_data.ipynb",
    "EA1_fundamentos/01_introduccion_spark.ipynb",
    "EA1_fundamentos/02_rdds_basico.ipynb",
    "EA1_fundamentos/03_dataframes_intro.ipynb",
    "EA1_fundamentos/04_arquitecturas_bigdata.ipynb",
    "EA1_fundamentos/05_gobierno_y_ciclo_de_vida.ipynb",
    "EA1_fundamentos/06_casos_de_arquitectura.ipynb",
    "EA2_etl_batch/01_ingesta_datos.ipynb",
    "EA2_etl_batch/02_transformacion_limpieza.ipynb",
    "EA2_etl_batch/03_spark_sql.ipynb",
    "EA2_etl_batch/04_hive_metastore.ipynb",
    "EA2_etl_batch/05_machine_learning_spark.ipynb",
    "EA2_etl_batch/06_visualizacion_datos.ipynb",
    "EA2_etl_batch/07_lakehouse_delta.ipynb",
    "EA2_etl_batch/08_pipeline_idempotente.ipynb",
    "EA2_etl_batch/09_modelo_estrella_y_dashboard.ipynb",
    "EA3_tiempo_real/02_ingesta_tiempo_real.ipynb",
    "EA3_tiempo_real/04_dashboard_tiempo_real.ipynb",
    "EA3_tiempo_real/05_streaming_sin_kafka.ipynb",
    "EA3_tiempo_real/06_watermarks_y_windows.ipynb",
    # Sin Kafka usa un "topic" de archivos; con BIGDATA_OFFLINE=1 usa la muestra grabada de la API.
    "EA3_tiempo_real/08_api_kafka_delta.ipynb",
    "extras/escala_mediana_duckdb_polars.ipynb",
    "extras/actividad_avistamientos.ipynb",
    "extras/actividad_cartas_magic.ipynb",
    "extras/actividad_netflix.ipynb",
    "extras/actividad_ventas.ipynb",
    "extras/actividad_vuelos.ipynb",
    "proyecto/caso_semestral_plantilla.ipynb",
]

RUTAS_CONTENEDOR = ["/home/jovyan/datos", "/home/jovyan/scripts", "/warehouse"]


def _entorno_disponible():
    return shutil.which("java") is not None and all(
        os.path.isdir(r) for r in RUTAS_CONTENEDOR
    )


# Cada notebook se ejecuta en un proceso nuevo: con ~28 kernels seguidos en el mismo proceso,
# nbclient llego a quedarse esperando para siempre en EA3-04 (widgets) aunque el notebook pasa solo.
# El proceso aparte aisla esos efectos y el timeout convierte un cuelgue en una falla.
EJECUTOR = """
import sys, nbformat, nbclient
nb = nbformat.read(sys.argv[1], as_version=4)
nbclient.NotebookClient(nb, timeout=900, kernel_name="python3",
                        resources={"metadata": {"path": sys.argv[2]}}).execute()
"""


@pytest.mark.notebooks
@pytest.mark.skipif(
    not _entorno_disponible(),
    reason="faltan Java o las rutas /home/jovyan del contenedor",
)
@pytest.mark.parametrize("relativo", NOTEBOOKS)
def test_notebook_se_ejecuta(relativo, tmp_path):
    ruta = RAIZ / "notebooks" / relativo
    # Sin red: los notebooks que descargan (TLC, API del USGS) usan las muestras de datos/.
    entorno = {**os.environ, "BIGDATA_OFFLINE": "1"}
    try:
        r = subprocess.run(
            [sys.executable, "-c", EJECUTOR, str(ruta), str(tmp_path)],  # tmp_path: no ensuciar el repo
            env=entorno,
            check=False,  # el codigo de salida se revisa abajo para mostrar el error
            capture_output=True,
            text=True,
            timeout=1200,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{relativo} no termino en 20 minutos")
    assert r.returncode == 0, r.stderr[-4000:]
