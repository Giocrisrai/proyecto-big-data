# Imagen fijada a una version de Spark concreta (antes: :latest, que hoy ya trae Spark 4.3
# y rompia los paquetes spark-sql-kafka fijados a otra version). Para actualizar, elegir un tag
# spark-X.Y.Z de https://quay.io/repository/jupyter/pyspark-notebook?tab=tags y alinear
# "pyspark" en pyproject.toml. Se usa 4.2.x porque es la linea mas nueva que soporta Delta Lake.
FROM quay.io/jupyter/pyspark-notebook:spark-4.2.1

# Instalar uv (gestor de paquetes de Astral), version fijada para builds reproducibles
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /usr/local/bin/uv

# Copiar e instalar dependencias Python con uv
COPY requirements.txt /tmp/requirements.txt
RUN uv pip install --system --no-cache -r /tmp/requirements.txt

# PySpark viene con Spark (no por pip): lo exponemos para "python script.py" fuera del kernel.
# El nombre del zip de py4j cambia solo al subir de Spark; verificar con: ls $SPARK_HOME/python/lib
ENV PYTHONPATH="${SPARK_HOME}/python:${SPARK_HOME}/python/lib/pyspark.zip:${SPARK_HOME}/python/lib/py4j-0.10.9.9-src.zip:${PYTHONPATH}"
ENV PYSPARK_PYTHON=python3
ENV PYSPARK_DRIVER_PYTHON=python3
ENV UV_SYSTEM_PYTHON=1

# Warehouse compartido con los contenedores de Hive (mismo path, volumen comun).
# 1777 para permitir escritura de usuarios con UID distinto (jovyan / hive).
USER root
RUN mkdir -p /warehouse && chmod 1777 /warehouse
USER ${NB_UID}

# Directorio de trabajo
WORKDIR /home/jovyan
