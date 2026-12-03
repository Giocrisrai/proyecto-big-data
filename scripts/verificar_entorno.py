#!/usr/bin/env python3
"""
Script de verificacion del entorno Big Data.
Ejecutar dentro de JupyterLab para confirmar que todo funciona.

Uso:
    %run /home/jovyan/scripts/verificar_entorno.py
"""

import os
import sys


def check(nombre, funcion):
    """Ejecuta una verificacion y muestra el resultado."""
    try:
        resultado = funcion()
        if resultado:
            print(f"  [PASS] {nombre}")
            return True
        else:
            print(f"  [FAIL] {nombre}")
            return False
    except Exception as e:  # noqa: BLE001 - se informa cualquier fallo como [FAIL]
        print(f"  [FAIL] {nombre} -> {e}")
        return False


def verificar_python():
    """Verifica version de Python (PySpark 4.2 exige >= 3.10; 4.3 exige >= 3.11)."""
    return sys.version_info >= (3, 11)


def verificar_pyspark():
    """Verifica que PySpark esta instalado y puede crear SparkSession (Spark >= 4.2)."""
    from pyspark.sql import SparkSession
    spark = SparkSession.builder \
        .appName("verificacion_entorno") \
        .master("local[*]") \
        .getOrCreate()
    version = spark.version
    spark.stop()
    print(f"    Version detectada: Spark {version}")
    try:
        major, minor = (int(x) for x in version.split(".")[:2])
    except ValueError:
        return False
    return (major, minor) >= (4, 2)


def verificar_librerias():
    """Verifica librerias Python necesarias."""
    librerias = ["pandas", "pyarrow", "numpy", "matplotlib", "seaborn", "openpyxl", "plotly"]
    faltantes = []
    for lib in librerias:
        try:
            __import__(lib)
        except ImportError:
            faltantes.append(lib)
    if faltantes:
        print(f"    Faltantes: {', '.join(faltantes)}")
        return False
    return True


def verificar_datasets():
    """Verifica que los datasets estan accesibles."""
    datos_dir = "/home/jovyan/datos"
    archivos = [
        "flights.csv", "sales.csv", "stores.csv",
        "netflix_titles.csv", "ufo_sightings.xlsx", "cartas_magic.csv"
    ]
    faltantes = [a for a in archivos if not os.path.exists(os.path.join(datos_dir, a))]
    if faltantes:
        print(f"    Faltantes: {', '.join(faltantes)}")
        return False
    return True


def verificar_spark_csv():
    """Verifica que Spark puede leer un CSV."""
    from pyspark.sql import SparkSession
    spark = SparkSession.builder \
        .appName("verificacion_csv") \
        .master("local[*]") \
        .getOrCreate()
    df = spark.read.csv("/home/jovyan/datos/flights.csv", header=True, inferSchema=True, nullValue="NA")
    count = df.count()
    spark.stop()
    return count > 0


def verificar_spark_operaciones():
    """Verifica operaciones basicas de Spark."""
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    spark = SparkSession.builder \
        .appName("verificacion_ops") \
        .master("local[*]") \
        .getOrCreate()
    df = spark.read.csv("/home/jovyan/datos/stores.csv", header=True, inferSchema=True)
    resultado = df.groupBy("Type").agg(F.count("*").alias("total"))
    count = resultado.count()
    spark.stop()
    return count > 0


def verificar_parquet():
    """Verifica escritura y lectura de Parquet."""
    from pyspark.sql import SparkSession
    spark = SparkSession.builder \
        .appName("verificacion_parquet") \
        .master("local[*]") \
        .getOrCreate()
    parquet_path = "/tmp/verificacion_parquet"
    df = spark.createDataFrame([(1, "test"), (2, "ok")], ["id", "valor"])
    df.write.mode("overwrite").parquet(parquet_path)
    df_leido = spark.read.parquet(parquet_path)
    count = df_leido.count()
    spark.stop()
    return count == 2


def verificar_kafka():
    """Verifica conexion a Kafka."""
    from kafka import KafkaProducer
    producer = KafkaProducer(
        bootstrap_servers="kafka:29092",
        request_timeout_ms=5000,
        max_block_ms=5000
    )
    producer.close()
    return True


def verificar_analytics():
    """Verifica base analytics y tabla ventas_agg (alimenta Grafana)."""
    # No se instala nada en caliente: en un entorno uv no existe pip y, ademas, una
    # verificacion no debe modificar el entorno. psycopg2-binary viene en la imagen
    # Docker y en pyproject.toml.
    try:
        import psycopg2
    except ImportError:
        print("    Falta psycopg2: reconstruye la imagen o ejecuta 'uv sync'")
        return False

    conn = psycopg2.connect(
        host="postgres",
        dbname="analytics",
        user="hive",
        password="hive_metastore",
        connect_timeout=5,
    )
    try:
        cur = conn.cursor()
        cur.execute("SELECT to_regclass('public.ventas_agg') IS NOT NULL;")
        ok = bool(cur.fetchone()[0])
        cur.close()
        if not ok:
            print("    Tip: ejecuta ./scripts/iniciar_dashboard_vivo.sh")
        return ok
    finally:
        conn.close()


def verificar_grafana():
    """Verifica que Grafana responde (puerto interno 3000)."""
    import urllib.request
    with urllib.request.urlopen("http://grafana:3000/api/health", timeout=5) as resp:
        return resp.status == 200


def verificar_hive():
    """Verifica que el Hive Metastore este accesible (puerto thrift 9083).

    Nota: NO se usa Spark para esto. El cliente Hive que trae Spark 4.x (v2.3)
    no es compatible con el metastore Hive 4.x de este entorno, asi que las
    operaciones de tabla desde Spark fallan o se cuelgan. El catalogo Hive se
    trabaja con su motor nativo (HiveServer2 + beeline). Aqui solo comprobamos
    que el servicio del metastore responde en su puerto.
    """
    import socket
    with socket.create_connection(("hive-metastore", 9083), timeout=5):
        return True


def main():
    print("=" * 55)
    print("  VERIFICACION DEL ENTORNO BIG DATA")
    print("  Curso BIY7131 - DUOC 2027-1")
    print("=" * 55)

    total = 0
    pasados = 0
    pasados_basicas = 0

    # --- Verificaciones basicas (perfil basico) ---
    print("\n--- Verificaciones basicas ---")
    basicas = [
        ("Python >= 3.11", verificar_python),
        ("PySpark instalado (Spark >= 4.2)", verificar_pyspark),
        ("Librerias Python (pandas, numpy, matplotlib, etc.)", verificar_librerias),
        ("Datasets accesibles", verificar_datasets),
        ("Spark puede leer CSV", verificar_spark_csv),
        ("Spark groupBy/agg funciona", verificar_spark_operaciones),
        ("Spark escribe/lee Parquet", verificar_parquet),
    ]

    for nombre, func in basicas:
        total += 1
        if check(nombre, func):
            pasados += 1
            pasados_basicas += 1

    # --- Verificaciones perfil completo ---
    print("\n--- Verificaciones perfil completo (opcional) ---")
    avanzadas = [
        ("Kafka accesible", verificar_kafka),
        ("Hive Metastore accesible", verificar_hive),
        ("Postgres analytics + ventas_agg", verificar_analytics),
        ("Grafana accesible", verificar_grafana),
    ]

    for nombre, func in avanzadas:
        total += 1
        if check(nombre, func):
            pasados += 1

    # --- Resumen ---
    print("\n" + "=" * 55)
    print(f"  RESULTADO: {pasados}/{total} verificaciones pasaron")
    basico_ok = pasados_basicas == len(basicas)
    if basico_ok:
        print("  Entorno basico OK - listo para EA1 y EA2")
    if pasados == total:
        print("  Entorno completo OK - listo para EA3")
    elif not basico_ok:
        print("  ATENCION: hay problemas en el entorno basico")
        print("  Revisa la GUIA_INSTALACION.md para soluciones")
    print("=" * 55)


if __name__ == "__main__":
    main()
