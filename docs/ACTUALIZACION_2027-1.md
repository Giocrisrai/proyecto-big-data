# Actualización del material BIY7131 para 2027-1

Revisión hecha en diciembre de 2026 contra documentación oficial, changelogs, PyPI, Maven Central y
los registros de imágenes (Docker Hub, Quay, GHCR). Rama: `actualizacion-2027-1`.

**Estados:** ✅ aplicado y verificado · 🟡 aplicado, verificado en parte · 📝 propuesto (no aplicado) · ℹ️ sin cambio (vigente).

Las rutas `archivo:línea` se refieren a `origin/main` antes de esta actualización.

---

## 1. Decisión de versiones (resumen)

| Componente | Antes | Ahora | Por qué |
|---|---|---|---|
| Spark (imagen Jupyter) | `pyspark-notebook:latest` (sin fijar) | `pyspark-notebook:spark-4.2.1` | `latest` ya trae Spark 4.3.0 (3-dic-2026) y rompía el conector Kafka fijado a 4.1.2. Se queda en **4.2** porque es la línea más nueva que soporta **Delta Lake** (delta-spark 4.4.1 compila contra Spark 4.2.0). Iceberg 1.12 solo publica runtime hasta Spark 4.1 |
| pyspark (uv) | `>=3.5.0` (lock 4.1.1) | `>=4.2.1,<4.3` (lock 4.2.1) | Mismo Spark en local y en Docker |
| pandas | `>=2.1` (lock 3.0.1; la imagen traía 2.3.3) | `>=3.0` en ambos (lock 3.1.2) | Ver §2.2: funciona, con un aviso oficial de PySpark |
| Cliente Kafka | `kafka-python-ng` 2.2.3 | `kafka-python` 3.0.13 | El fork no publica desde oct-2024; el original volvió a mantenerse y declara compatibilidad con Kafka 4.3 |
| Kafka | `apache/kafka:3.9.0` + contenedor `zookeeper:3.9` | `apache/kafka:4.4.0` (KRaft), sin ZooKeeper | Kafka 4.0 eliminó ZooKeeper; el contenedor de ZooKeeper ya no se usaba |
| PostgreSQL | `postgres:16-alpine` | `postgres:18-alpine` | Mayor vigente; cambia el punto de montaje del volumen |
| Hive | `apache/hive:4.0.1` | `apache/hive:4.2.1` | Última estable |
| Prometheus | `v3.1.0` | `v3.16.0` | Última estable |
| cAdvisor | `gcr.io/cadvisor/cadvisor:v0.49.1` | `ghcr.io/google/cadvisor:v0.61.1` | Desde v0.53.0 se publica en GHCR |
| kafka-exporter | `v1.8.0` | `v1.11.0` | Última estable (v1.12.0 es pre-release) |
| Grafana | `grafana/grafana-oss:11.4.0` | `grafana/grafana:13.3.2` | `grafana-oss` dejó de actualizarse desde 12.4.0 |
| uv en la imagen | `ghcr.io/astral-sh/uv:latest` | `ghcr.io/astral-sh/uv:0.13.7` | Builds reproducibles |

---

## 2. Inventario de obsolescencia

### 2.1 Spark 4.x

| Qué | Dónde | Estado | Reemplazo / acción | Fuente |
|---|---|---|---|---|
| Imagen sin versión fija: `latest` saltó a Spark 4.3.0 | `docker/jupyter-spark/Dockerfile:1` | ✅ | Fijada a `spark-4.2.1` | [Tags Quay](https://quay.io/repository/jupyter/pyspark-notebook?tab=tags) |
| Conector `spark-sql-kafka-0-10_2.13:4.1.2` fijo (debe coincidir con la versión de Spark) | `notebooks/DEMO_servicios_vs_nube.ipynb:78`, `notebooks/EA3_tiempo_real/03_spark_structured_streaming.ipynb:107`, `scripts/streaming_a_postgres.py:28`, `docs/guias/generacion_datos_sinteticos.md:161` | ✅ | Se arma con `pyspark.__version__` | [Structured Streaming + Kafka](https://spark.apache.org/docs/latest/streaming/structured-streaming-kafka-integration.html) |
| `pyspark>=3.5.0` | `pyproject.toml:7`, `docs/guias/uv_gestor_paquetes.md:150` | ✅ | `>=4.2.1,<4.3` | [PyPI pyspark](https://pypi.org/project/pyspark/) |
| Sin `pyarrow`: desde Spark 4.2 el intercambio JVM↔Python usa Arrow por defecto (`spark.sql.execution.arrow.pyspark.enabled=true`) | `pyproject.toml` | ✅ | `pyarrow>=18` (mínimo de PySpark 4.2) | [Upgrading PySpark](https://spark.apache.org/docs/latest/api/python/migration_guide/pyspark_upgrade.html) |
| Arrow por defecto falla con columnas de tipos mezclados al convertir el Excel de avistamientos (`Expected bytes, got a 'datetime.time' object`); hacía *fallback* con `UserWarning` | `notebooks/EA2_etl_batch/01_ingesta_datos.ipynb` (celda 12) | ✅ | Se normalizan las columnas `object` a `str` antes de `createDataFrame`, explicando el porqué; pista en `extras/actividad_avistamientos.ipynb` | idem |
| ANSI SQL activo por defecto desde Spark 4.0 (errores en vez de `NULL` en casts/divisiones inválidas) | Todos los notebooks Spark | ℹ️ | Los 21 notebooks sin servicios corren sin errores con ANSI activo; nada que cambiar. Vale la pena **enseñarlo** (ver Propuestas) | [SQL migration guide 3.5→4.0](https://spark.apache.org/docs/latest/sql-migration-guide.html) |
| Python mínimo: PySpark 4.1 dejó 3.9, 4.3 deja 3.10 | `scripts/verificar_entorno.py:32` (`>= 3.10`) | ✅ | `>= 3.11` (también lo exige pandas 3) | [Upgrading PySpark](https://spark.apache.org/docs/latest/api/python/migration_guide/pyspark_upgrade.html) |
| Verificación exige Spark ≥ 3.5 | `scripts/verificar_entorno.py:36,48` | ✅ | ≥ 4.2 | — |
| Cliente Hive embebido de Spark (2.3) incompatible con el metastore Hive 4.x | `notebooks/EA2_etl_batch/04_hive_metastore.ipynb` | ℹ️ | Se mantiene el metastore embebido (Derby). Ojo: Spark 4.2 **depreca la fuente JDBC de Derby** (no el metastore embebido) | [SQL migration guide 4.1→4.2](https://spark.apache.org/docs/latest/sql-migration-guide.html) |
| RDDs (`sc.parallelize`, `sc.textFile`) | `notebooks/EA1_fundamentos/02_rdds_basico.ipynb` | ℹ️ | Siguen soportados en Spark clásico, pero **no existen en Spark Connect**. Mantener como concepto histórico (ver Propuestas) | [Spark Connect overview](https://spark.apache.org/docs/latest/spark-connect-overview.html) |
| Spark 4.3 (30-oct-2026): Real-Time Mode estable, REST de Spark Connect, SCD2 con Auto CDC | — | 📝 | Subir a 4.3 cuando Delta publique soporte | [Release 4.3.0](https://spark.apache.org/releases/spark-release-4-3-0.html) |

### 2.2 pandas 3

| Qué | Dónde | Estado | Reemplazo / acción | Fuente |
|---|---|---|---|---|
| La imagen Docker instalaba pandas 2.3.3 (base) y uv pandas 3: entornos distintos | `docker/jupyter-spark/requirements.txt:2` | ✅ | `pandas>=3.0.0` en ambos | [pandas 3.0 whatsnew](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html) |
| Copy-on-Write: la asignación encadenada (`df[a][b] = x`) deja de modificar el original | Notebooks | ℹ️ | Búsqueda de patrones `][...] =`, `inplace=True`, `fillna(method=)`, `applymap`, `== object`: **ninguno** en código pandas | idem |
| dtype `str` por defecto (antes `object`) | `EA2-01` (Excel) | ✅ | Usado a favor: `astype("str")` para columnas mezcladas | idem |
| Resolución de fechas por defecto en microsegundos (`datetime64[us]`) | `EA2-06` (`pd.to_datetime`) | ℹ️ | Solo se grafica; no hay conversión a enteros | idem |
| **PySpark 4.2.1 (y 4.3.0 y `master`) emite `FutureWarning: PySpark does not yet fully support pandas >= 3.0.0 … recommended pandas < 3.0.0`** | Al primer `toPandas()` / `createDataFrame(pandas)` | ✅ | **Decidido: se mantiene pandas 3.** Los notebooks sin servicios corren completos y sin diferencias de resultado. El aviso es genérico (apunta sobre todo a la API pandas-on-Spark, que el curso no usa). `EA1-01` lo explica a los alumnos y trae una celda que lo silencia **solo a él** (`warnings.filterwarnings("ignore", message="PySpark does not yet fully support pandas", category=FutureWarning)`). Volver atrás si aparece un fallo real en aula = `pandas>=2.3,<3` en `pyproject.toml` y `requirements.txt` | [`pyspark/sql/pandas/utils.py` v4.2.1](https://github.com/apache/spark/blob/v4.2.1/python/pyspark/sql/pandas/utils.py) |

### 2.3 Kafka

| Qué | Dónde | Estado | Reemplazo / acción | Fuente |
|---|---|---|---|---|
| Servicio `zookeeper` levantado sin uso (Kafka ya corría en KRaft) | `docker-compose.yml:43-51` | ✅ | Eliminado. Kafka 4.0 (mar-2025) quitó ZooKeeper | [Anuncio Kafka 4.0](https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/) |
| `apache/kafka:3.9.0` | `docker-compose.yml:54` | ✅ | `4.4.0` (22-oct-2026) | [Descargas Kafka](https://kafka.apache.org/community/downloads/) |
| `CLUSTER_ID=bigdata-kafka-cluster-001` no es un UUID base64 | `docker-compose.yml:69` | ✅ | UUID válido de 22 caracteres + cómo generar otro | [KRaft ops](https://kafka.apache.org/documentation/#kraft) |
| `kafka-python-ng` (fork sin releases desde oct-2024) | `pyproject.toml:14`, `requirements.txt:13`, `scripts/generar_datos_streaming.py:396` | ✅ | `kafka-python>=3.0` (misma API `from kafka import …`) | [PyPI kafka-python](https://pypi.org/project/kafka-python/), [PyPI kafka-python-ng](https://pypi.org/project/kafka-python-ng/) |
| kafka-python 3.0 (jun-2026): las `lambda` como `value_serializer`/`value_deserializer` y `NewTopic` en `create_topics` quedan obsoletas (`DeprecationWarning` visible en los notebooks) | `notebooks/EA3_tiempo_real/01_kafka_introduccion.ipynb:88,111,132,157,183,192,221`, `notebooks/DEMO_servicios_vs_nube.ipynb:92,123`, `scripts/generar_datos_streaming.py` | ✅ | `kafka.serializer.JsonSerializer()` y `create_topics({"topic": {"num_partitions": n, "replication_factor": 1}})`; verificado sin avisos contra Kafka 4.4 | [CHANGES.md kafka-python 3.0.0](https://github.com/dpkp/kafka-python/blob/master/CHANGES.md) |
| `confluent-kafka` (librdkafka) es el cliente de producción más usado | — | 📝 | No se cambia: `kafka-python` es Python puro y más didáctico. Mencionarlo en clase | [PyPI confluent-kafka](https://pypi.org/project/confluent-kafka/) |
| Texto del curso: "Coordinación: ZooKeeper", "verifica que Zookeeper está corriendo" | `notebooks/EA1_fundamentos/04_arquitecturas_bigdata.ipynb:99`, `README.md:365`, `GUIA_INSTALACION.md:363` | ✅ | KRaft | idem |
| Broker fijo `kafka:29092` en el generador | `scripts/generar_datos_streaming.py` | ✅ | Variable `KAFKA_BOOTSTRAP` (por defecto `kafka:29092`) para usarlo desde el host | — |

### 2.4 Hive frente a formatos de tabla abiertos

| Qué | Dónde | Estado | Reemplazo / acción | Fuente |
|---|---|---|---|---|
| Hive Metastore + tablas Parquet como único modelo de "tablas" del curso | `EA2-04` | 🟡 | Se mantiene (sigue siendo el catálogo de referencia) y se agrega **`EA2-07 lakehouse_delta`**: ACID, `UPDATE/DELETE/MERGE`, `DESCRIBE HISTORY`, *time travel*, `RESTORE`, control de esquema, `OPTIMIZE` | [Delta Lake docs](https://docs.delta.io/latest/index.html), [Maven delta-spark](https://repo1.maven.org/maven2/io/delta/delta-spark_2.13/) |
| Compatibilidad: delta-spark 4.4.1 compilado con Spark 4.2.0 y en PyPI declara `pyspark<=4.2.0` | — | ✅ | Se usa por `spark.jars.packages` (solo SQL), sin el paquete pip, así no choca con pyspark 4.2.1. Verificado en Spark 4.2.1 | [PyPI delta-spark](https://pypi.org/project/delta-spark/) |
| Iceberg: `iceberg-spark-runtime` 1.12 solo existe para Spark 4.0 y 4.1 | — | 📝 | Ver Propuestas | [Maven iceberg-spark-runtime-4.1](https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-4.1_2.13/) |
| `apache/hive:4.0.1`, driver JDBC 42.7.4 | `docker/hive/Dockerfile:1,9` | ✅ | `4.2.1`, driver 42.7.15. Ojo: en 4.2.1 `beeline` necesita TTY (`docker exec -it`, como ya indican las guías); sin TTY falla con `Unable to create a terminal` | [Docker Hub apache/hive](https://hub.docker.com/r/apache/hive/tags) |

### 2.5 Imágenes Docker y versiones

| Qué | Dónde | Estado | Reemplazo / acción | Fuente |
|---|---|---|---|---|
| **Bitnami**: desde el 28-ago-2025 el catálogo `docker.io/bitnami` dejó de publicar; las etiquetas versionadas se movieron a `bitnamilegacy` (sin actualizaciones) | `GUIA_INSTALACION.md:503` (`docker rmi bitnami/spark:3.5 bitnami/kafka:3.7 bitnami/zookeeper:3.9`), `docs/referencias/labs_google_skillsboost.md:86-87` | ✅ / ℹ️ | El compose ya **no** usa Bitnami (bien). Se corrigió la guía de desinstalación. En `labs_google_skillsboost.md` "(Bitnami)" describe imágenes de los labs de Google, no de este repo: se deja | [bitnami/containers#83267](https://github.com/bitnami/containers/issues/83267) |
| `grafana/grafana-oss` sin actualizaciones desde 12.4.0 | `docker-compose.yml:175` | ✅ | `grafana/grafana:13.3.2` (misma edición OSS) | [Grafana: Run Docker image](https://grafana.com/docs/grafana/latest/setup-grafana/installation/docker/) |
| Datasource Postgres con `database:` de nivel superior (la configuración documentada lo ubica en `jsonData.database`) y `postgresVersion: 1600` | `docker/grafana/provisioning/datasources/datasources.yml:15,21` | ✅ | `jsonData.database`, `postgresVersion: 1800` | [Grafana PostgreSQL datasource](https://grafana.com/docs/grafana/latest/datasources/postgres/configure/) |
| `gcr.io/cadvisor/cadvisor:v0.49.1` (versiones nuevas ya no se publican ahí: `v0.61.1` no existe en gcr.io) | `docker-compose.yml:150` | ✅ | `ghcr.io/google/cadvisor:v0.61.1` | [README cAdvisor](https://github.com/google/cadvisor#quick-start-running-cadvisor-in-a-docker-container) |
| `prom/prometheus:v3.1.0` | `docker-compose.yml:137` | ✅ | `v3.16.0` | [Releases Prometheus](https://github.com/prometheus/prometheus/releases) |
| `danielqsj/kafka-exporter:v1.8.0` | `docker-compose.yml:164` | ✅ | `v1.11.0` | [Releases kafka_exporter](https://github.com/danielqsj/kafka_exporter/releases) |
| `postgres:16-alpine` (vigente hasta 2028, pero 18 es la mayor actual) | `docker-compose.yml:75` | ✅ | `postgres:18-alpine`, volumen montado en `/var/lib/postgresql` (en 18 montar `.../data` falla). Instalaciones previas: `docker compose --profile completo down -v` | [docker-library/postgres#1259](https://github.com/docker-library/postgres/pull/1259) |
| `ghcr.io/astral-sh/uv:latest` | `docker/jupyter-spark/Dockerfile:4`, `docs/guias/uv_gestor_paquetes.md:23` | ✅ | `0.13.7` | [uv Docker](https://docs.astral.sh/uv/guides/integration/docker/) |
| `[tool.uv] dev-dependencies` en la guía (reemplazado por `[dependency-groups]`, PEP 735) | `docs/guias/uv_gestor_paquetes.md:157` | ✅ | `[dependency-groups]` | [uv: dependency groups](https://docs.astral.sh/uv/concepts/projects/dependencies/#development-dependencies) |
| Comando `docker-compose` (Compose v1, sin soporte desde jul-2023) en 30+ lugares | `README.md`, `GUIA_INSTALACION.md`, 7 notebooks | ✅ | `docker compose` | [Migrate to Compose v2](https://docs.docker.com/compose/releases/migrate/) |

### 2.6 Calidad de código y CI

| Qué | Dónde | Estado | Reemplazo / acción | Fuente |
|---|---|---|---|---|
| `verificar_entorno.py` ejecuta `pip install psycopg2-binary` en caliente (no hay pip en un venv uv; además una verificación no debe instalar) | `scripts/verificar_entorno.py:139-149` | ✅ | `psycopg2-binary` declarado en `pyproject.toml`; si falta, se informa | [uv pip interface](https://docs.astral.sh/uv/pip/) |
| `generar_timestamp(base=datetime.now())`: el valor por defecto se evalúa una vez al importar | `scripts/generar_datos_streaming.py:159` | ✅ | `base=None` + prueba de regresión | [Python FAQ: default values](https://docs.python.org/3/faq/programming.html#why-are-default-values-shared-between-objects) |
| Bug: `F.avg("response_time")` pero el generador produce `response_time_ms` (el notebook fallaba) | `notebooks/EA3_tiempo_real/02_ingesta_tiempo_real.ipynb:228` | ✅ | `response_time_ms` | — |
| `sns.boxplot(..., palette=...)` sin `hue` (deprecado en seaborn 0.14) | `notebooks/EA2_etl_batch/06_visualizacion_datos.ipynb` | ✅ | `hue="Type", legend=False` | [seaborn v0.13 release notes](https://seaborn.pydata.org/whatsnew/v0.13.0.html) |
| ruff 0.16+ amplió el conjunto de reglas por defecto: 0.15.8 pasaba, 0.17.6 reportaba 8 problemas | `scripts/` | ✅ | Corregidos (imports, `if` anidado, variable sin uso, *shebang* sin +x, `except Exception` justificado) | [Ruff default rules](https://docs.astral.sh/ruff/default-rules/) |
| `[tool.uv] environments = ["python_full_version >= '3.11.5'"]` quedó redundante con `requires-python >=3.11.5` y hacía fallar `uv sync --locked` / `uv lock --check` ("change in supported environments") | `pyproject.toml` | ✅ | Eliminado; el mínimo 3.11.5 queda en `requires-python` | [uv: resolution environments](https://docs.astral.sh/uv/concepts/resolution/#limited-resolution-environments) |
| Sin CI ni pruebas | — | ✅ | `.github/workflows/ci.yml` + `tests/` (ver §3) | — |
| Acciones de GitHub | — | ✅ | `actions/checkout@v7`, `actions/setup-java@v6`, `actions/cache@v6`, `astral-sh/setup-uv@v10.4.2` (setup-uv ya no publica la etiqueta móvil `v10`) | [checkout](https://github.com/actions/checkout/releases), [setup-uv](https://github.com/astral-sh/setup-uv/releases) |

---

## 3. Qué se agregó

- **`notebooks/EA2_etl_batch/07_lakehouse_delta.ipynb`**: lakehouse con Delta Lake sobre las ventas del curso (perfil básico; descarga ~10 MB de Maven la primera vez).
- **`notebooks/extras/escala_mediana_duckdb_polars.ipynb`**: la misma consulta en pandas, Polars, DuckDB y Spark; comprueba que los cuatro dan lo mismo, compara tiempos y muestra Parquet/Arrow como idioma común.
- **`tests/`**: pruebas del generador (todos los tipos, calidad baja, CSV/JSONL, regresión del timestamp) y de `verificar_entorno` (regresión de `pip install`); `tests/test_notebooks.py` ejecuta los 21 notebooks que no necesitan servicios.
- **`.github/workflows/ci.yml`**: `ruff check` + `pytest` de scripts; job aparte con Java 21 que ejecuta los notebooks (replica las rutas `/home/jovyan` con enlaces simbólicos).

---

## 4. Resultado de la verificación (3-dic-2026, MacBook M1 + OrbStack)

| Qué | Cómo | Resultado |
|---|---|---|
| Lint | `uv run ruff check .` (ruff 0.17.6) | ✅ sin hallazgos |
| Lock | `uv lock --check`, `uv sync --locked` | ✅ |
| Pruebas de scripts | `uv run pytest -m "not notebooks"` en macOS | ✅ 15/15 (las 2 regresiones fallan con el código anterior, comprobado) |
| 21 notebooks sin servicios, **dentro de la imagen del curso** (Spark 4.2.1, Java 21, Python 3.13, pandas 3.1.2) | `pytest tests/` en `biy7131-big-data-jupyter-spark` | ✅ 36/36 (21 notebooks + 15 scripts) en 5 min 29 s |
| Mismos 21 notebooks **como en CI** (Ubuntu + Temurin 21 + `uv sync --locked`, pyspark 4.2.1 desde PyPI) | Pasos de `ci.yml` reproducidos en `eclipse-temurin:21-jdk` | ✅ 21/21 en 5 min 43 s; ruff y pytest de scripts ✅ |
| Workflow | `actionlint` | ✅ |
| Perfil completo | `docker compose --profile completo up -d --build` | ✅ 9 servicios arriba; Kafka 4.4 formatea en KRaft con el nuevo `CLUSTER_ID`; Hive 4.2.1 inicializa su esquema en Postgres 18 |
| `verificar_entorno.py` | dentro de `bigdata-jupyter` | ✅ 11/11 |
| Notebooks con Kafka | `EA3-01`, `EA3-03`, `DEMO` ejecutados completos contra el broker | ✅ sin `DeprecationWarning` de kafka-python; topics creados con la API de diccionarios |
| Pipeline Grafana | `iniciar_dashboard_vivo.sh 120 5` | ✅ Kafka → Spark Structured Streaming (conector 4.2.1) → Postgres 18 → Grafana 13.3.2: 9/9 consultas SQL de paneles OK, ambos datasources "OK", 9/10 consultas PromQL con datos |
| HiveServer2 | `beeline` con TTY: crear tabla Parquet, insertar, contar | ✅ `version() = 4.2.1` |

**No verificado / observaciones:**

- **CI en GitHub**: no se hizo *push* (por instrucción); se reprodujeron sus pasos localmente en Linux. El primer run real podría revelar diferencias de red (descarga de Delta desde Maven) o de tiempos.
- Panel **"Lag de consumidores Kafka"** sin datos: Spark Structured Streaming no confirma *offsets* en grupos de consumidores de Kafka, así que el panel solo muestra algo con consumidores clásicos (p. ej. tras EA3-01). Comportamiento previo, no introducido por la actualización.
- `EA3-07` (`%run streaming_a_postgres.py` bloquea por diseño) no se ejecutó como notebook; su pipeline se verificó con el script equivalente.
- Con **tres cargas Spark en paralelo** en el Mac, `EA3-04` (widgets) se colgó una vez y falló una vez con `AssertionError` del cliente de notebooks; aislado pasó 8/8 y en las dos corridas completas pasó. Parece contención de recursos, no del notebook; si aparece en CI, ejecutar los notebooks en serie (como ahora) basta.
- No se probó en Windows (`.bat`) ni en Mac Intel.
- PySpark emite el `FutureWarning` de pandas 3 en cada notebook que convierte a/desde pandas (ver §2.2).

---

## 5. Propuestas (no aplicadas)

Ordenadas por valor/esfuerzo. Esfuerzo: **S** ≤ 1 día · **M** 2-4 días · **L** ≥ 1 semana.

| # | Tema | Qué haría | Esfuerzo | Nota |
|---|---|---|---|---|
| 1 | **ANSI SQL en Spark 4** | 1 celda en `EA2-02` (limpieza): `CAST('abc' AS INT)` falla con ANSI; `try_cast` / `try_divide` como forma correcta. Es el cambio de comportamiento más visible de Spark 4 | S | Hoy los notebooks no lo tocan |
| 2 | **Structured Streaming + Kafka KRaft, versión moderna** | En `EA3-03`: checkpoint explícito, `foreachBatch` idempotente escribiendo a **Delta** (en vez de Parquet suelto), y mostrar `transformWithState` (API de estado de Spark 4) en un ejemplo de sesiones | M | Base ya existe; Delta ya está en el entorno |
| 3 | **Calidad de datos** | Contratos/validaciones sobre los datos sucios que ya genera `--calidad baja` (`iot_dirty_500.jsonl`): reglas con expectativas en SQL + Delta `CHECK constraints`; alternativa en Python: `pandera` (soporta pandas/Polars/PySpark) | S-M | Encaja en EA2-02 y EA3-05 |
| 4 | **Spark Connect** | Levantar `start-connect-server.sh` en el contenedor y conectar desde el host con `SparkSession.builder.remote("sc://localhost:15002")` (cliente liviano `pyspark-client` en PyPI). Explica la arquitectura cliente-servidor de Databricks/Dataproc Serverless y por qué los RDD no existen ahí | M | Requiere exponer el puerto 15002 y un notebook nuevo |
| 5 | **Orquestación** | Un DAG mínimo (ingesta → limpieza → Delta → agregado) con **Airflow 3** o **Dagster**, o algo más liviano como `prefect`. Alternativa sin servicio: Spark Declarative Pipelines (incluidas en Spark 4.1, CLI `spark-pipelines`) [release 4.1.0](https://spark.apache.org/releases/spark-release-4.1.0.html) | M-L | Agrega un servicio pesado al compose; evaluar si cabe en 8 GB |
| 6 | **Iceberg** | Notebook gemelo de `EA2-07` con Iceberg + catálogo REST (o `pyiceberg` + DuckDB sin Spark). Hoy obligaría a bajar a Spark 4.1 o a usarlo fuera de Spark | M | Esperar `iceberg-spark-runtime-4.2` |
| 7 | **Subir a Spark 4.3** | Real-Time Mode con estado (~100 ms), REST de Spark Connect, Auto CDC (SCD2) | S (cuando Delta lo soporte) | Bloqueado por Delta |
| 8 | **Ejecutar notebooks dentro de la imagen en CI** | Job adicional que construye `docker/jupyter-spark` y corre `pytest -m notebooks` adentro (idéntico a lo que usan los alumnos) | S | +5-8 min de CI |
| 9 | **Perfil completo en CI** | `docker compose --profile completo up` + ejecución de EA3-01/03/07 en CI | M | Lento y frágil; hoy se verifica a mano |

---

## 6. Dudas para el profesor

1. ~~**pandas 3 vs aviso de PySpark**~~ **Resuelto** (§2.2): se mantiene pandas 3 y se explica el aviso en `EA1-01`.
2. **Spark 4.2 en vez de 4.3**: se priorizó tener Delta Lake. Si prefieres 4.3 (lo último) se pierde `EA2-07` hasta que Delta publique soporte.
3. **Repo privado vs público**: el README aún dice a los alumnos que hagan *fork* y sincronicen con `Giocrisrai/proyecto-big-data` (público). ¿El repo de 2027-1 será este privado (y cómo accederán los alumnos) o se publicará una copia?
4. El README menciona una rama **`soluciones`** que no existe en `origin` (este repo). ¿Se migrará?
5. ~~`JUPYTER_TOKEN`/`GRAFANA_PASSWORD` por defecto~~ **Resuelto:** pasan a `bigdata2027` (`.env.example`, `docker-compose.yml`, README, guía). Quien ya tenga un `.env` copiado conserva su valor anterior hasta volver a copiarlo.
6. Los PDF de `docs/temas/` (Tema 6 Kafka, Tema 7 Hive) probablemente mencionan ZooKeeper y Hive como estado del arte; no se editaron.
