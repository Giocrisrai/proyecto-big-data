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
| `apache/hive:4.0.1`, driver JDBC 42.7.4 | `docker/hive/Dockerfile:1,9` | ✅ | `4.2.1`, driver 42.7.15. Ojo: en 4.2.1 `beeline` necesita TTY (`docker exec -it`, como ya indican las guías); sin TTY falla con `Unable to create a terminal`; en scripts, `docker exec -e TERM=dumb` | [Docker Hub apache/hive](https://hub.docker.com/r/apache/hive/tags) |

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
| 3 | **Calidad de datos** ✅ en parte (§7: `EA1-05`, `EA2-08`) | Contratos/validaciones sobre los datos sucios que ya genera `--calidad baja` (`iot_dirty_500.jsonl`): reglas con expectativas en SQL + Delta `CHECK constraints`; alternativa en Python: `pandera` (soporta pandas/Polars/PySpark) | S-M | Encaja en EA2-02 y EA3-05 |
| 4 | **Spark Connect** | Levantar `start-connect-server.sh` en el contenedor y conectar desde el host con `SparkSession.builder.remote("sc://localhost:15002")` (cliente liviano `pyspark-client` en PyPI). Explica la arquitectura cliente-servidor de Databricks/Dataproc Serverless y por qué los RDD no existen ahí | M | Requiere exponer el puerto 15002 y un notebook nuevo |
| 5 | **Orquestación** (🟡 §7: `EA2-08` deja el pipeline listo para orquestar; sin servicio) | Un DAG mínimo (ingesta → limpieza → Delta → agregado) con **Airflow 3** o **Dagster**, o algo más liviano como `prefect`. Alternativa sin servicio: Spark Declarative Pipelines (incluidas en Spark 4.1, CLI `spark-pipelines`) [release 4.1.0](https://spark.apache.org/releases/spark-release-4.1.0.html) | M-L | Agrega un servicio pesado al compose; evaluar si cabe en 8 GB |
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
6. ~~Los PDF de `docs/temas/`~~ **Resuelto** (§7): se retiraron (eran material de terceros) y se reemplazaron por apuntes propios que ya hablan de KRaft y de formatos de tabla abiertos.

---

## 7. Alineación con el programa del curso (dic-2026, segunda pasada)

Se contrastó el repositorio con el programa oficial de la asignatura (resultados de aprendizaje, indicadores de logro,
actividades y plan semanal). **No se copió** texto, láminas, enunciados, pautas ni rúbricas institucionales: solo se
usaron la numeración de actividades, los códigos de indicadores (IL) y el orden semanal para etiquetar el material propio.

### 7.1 Derechos de autor

| Qué | Acción |
|---|---|
| 12 PDF de `docs/temas/` (diapositivas de otra universidad) | Retirados. Reemplazo: 10 apuntes propios en Markdown (`docs/temas/01..10`) que enlazan documentación oficial y abierta |
| `docs/guias/despliegue_cluster_gcp.pdf` (plantilla de actividad de otra universidad) | Retirado; el README remite a la guía oficial de Dataproc y a los labs de Skills Boost |
| `docs/guias/guia_visualizacion.pdf` (Generalitat de Cataluña, 2019) | Se mantiene: licencia **CC BY 4.0** (verificada en el propio PDF); atribución en README y tema 10 |
| Datasets | Auditoría del 2026-12-04 en [`DATOS_Y_LICENCIAS.md`](DATOS_Y_LICENCIAS.md). Netflix: CC0 (verificado). **Magic** (© autores originales), **Walmart** (reglas de competencia de Kaggle) y **OVNI** (licencia no verificable) se retiraron del árbol y se reemplazaron por datos sintéticos con el mismo esquema (`scripts/generar_datos_batch.py`) |
| Historial de git | Los PDF (y los datasets Magic/Walmart/OVNI originales) siguen en commits anteriores. Si el repositorio se hará público, hay que reescribir el historial (`git filter-repo`) o publicar una copia sin historia. **No se hizo** (requiere *force push*) |

### 7.2 Numeración de actividades

Las cabeceras decían "Actividad 1.1 Intro a Spark", "2.7 Delta", "3.1b"… y no coincidían con el programa
(1.1 Big Data, 1.2 Ecosistema, 1.3 Gobierno, 1.4 Arquitecturas, 2.5 Data Lake…). **Se cambiaron las cabeceras, no los
nombres de archivo** (los forks de alumnos y enlaces siguen funcionando). Cada notebook dice ahora
"EAx · Notebook NN" y una línea **"Programa del curso: actividad · IL · semana"**. El mapa completo y la tabla
"antes → ahora" están en el README. Una prueba (`tests/test_estructura_notebooks.py`) exige esa línea.

### 7.3 Material nuevo

| Archivo | Actividad / IL | Qué cubre | En CI |
|---|---|---|---|
| `EA1_fundamentos/00_que_es_big_data.ipynb` | 1.1 · IL1.1, IL1.2 | 5V con casos propios, árbol "¿necesito Big Data?", batch vs streaming ejecutable, tabla GCP ↔ repo, misma consulta en pandas/DuckDB/Spark en 3 tamaños | ✅ |
| `EA1_fundamentos/05_gobierno_y_ciclo_de_vida.ipynb` | 1.3 · IL1.3 | Catálogo (`COMMENT`, `TBLPROPERTIES`, `DESCRIBE DETAIL`), calidad (`CHECK`, cuarentena), seudonimización y vista sin datos personales, registro de linaje, *time travel* para reproducir un reporte, retención (`DELETE` + `VACUUM`), supresión de un titular verificada leyendo los Parquet | ✅ |
| `EA1_fundamentos/06_casos_de_arquitectura.ipynb` | 1.4 · IL1.4 | Arquitecturas de referencia (Lambda, Kappa, lakehouse medallón, IoT, plataforma de ML), matriz de decisión ponderada en pandas con puntajes derivados de una rúbrica explícita, restricciones duras, sensibilidad, robustez y umbral de empate técnico, tres casos propios y ficticios (planta de agua, fraude en retail, plataforma educativa) con mapeo a GCP y al repositorio, ejercicio final y lista de verificación del informe | ✅ |
| `EA2_etl_batch/08_pipeline_idempotente.ipynb` | 2.1-2.5 · IL2.1-2.3 | Esquema explícito + registros corruptos, cuarentena, `dropDuplicates` + `MERGE`, `replaceWhere` por fecha, tabla `control_ejecuciones` (OK/OMITIDA/ERROR), pendientes, **pruebas de re-ejecución con `assert`** | ✅ |
| `EA2_etl_batch/09_modelo_estrella_y_dashboard.ipynb` | 2.3, 2.6 · IL2.3, IL2.4 | Taxis NYC (TLC, público): descarga con caché, reglas de calidad, modelo estrella (grano, dimensión de rol múltiple, integridad referencial), capa gold, dashboard Plotly de 4 gráficos y guía para Looker Studio/BigQuery. Motor: DuckDB | ✅ (muestra) |
| `EA3_tiempo_real/08_api_kafka_delta.ipynb` | 3.1, 3.2 · IL3.1, IL3.2 | REST vs WebSocket, *polling* a la API pública del USGS, productor a Kafka con clave (si hay Kafka) o "topic" de archivos, Structured Streaming con watermark + `dropDuplicatesWithinWatermark` + `foreachBatch`/`MERGE` a Delta, prueba de reenvío idempotente | ✅ (muestra, sin Kafka) |
| `proyecto/caso_semestral_plantilla.ipynb` + `docs/caso_semestral_plantilla.md` | transversal | Plantilla propia de caso semestral en 3 entregas + integración (diseño, pipeline batch con controles y panel, tiempo real), estructura de informe, lista de autoevaluación | ✅ |
| `docs/temas/*.md` | todas | Apuntes propios por tema | — |
| `datos/api/`, `datos/tlc/` | — | Muestras pequeñas (<150 KB) para trabajar sin red y para CI | — |
| `tests/test_estructura_notebooks.py` | — | Todo notebook está en CI o declarado como "requiere servicios"; cabecera con actividad; notebooks nuevos sin salidas; muestras presentes | ✅ |

Variables nuevas: `BIGDATA_OFFLINE=1` (usar muestras; la prueba de notebooks la fija), `BIGDATA_CACHE` (carpeta de
descargas, por defecto `/home/jovyan/work/cache/tlc`), `KAFKA_BOOTSTRAP` (ya existía en el generador).

### 7.4 Cobertura por indicador después de los cambios

| IL | Antes | Ahora | Material |
|---|---|---|---|
| IL1.1 Qué es Big Data y su contexto | parcial | **completo** | `EA1-00`, tema 01 |
| IL1.2 Herramientas del ámbito | parcial | **completo** | `EA1-00` (GCP ↔ repo, medición), `EA1-01..03`, `DEMO`, tema 08 |
| IL1.3 Gobierno y ciclo de vida | **nada** | **completo** | `EA1-05`, tema 09 |
| IL1.4 Arquitecturas | parcial | **completo** | `EA1-04`, `EA1-06` (arquitecturas de referencia, matriz de decisión, tres casos propios), tema 11, plantilla del caso |
| IL2.1 Cargas batch | completo | completo | `EA2-01`, `EA2-08`, `EA2-09` (Parquet remoto con caché) |
| IL2.2 Almacenar para limpiar y transformar | completo | completo | `EA2-02`, `EA2-07`, `EA2-08` |
| IL2.3 Limpieza, transformación y almacenamiento | parcial | **completo** | `EA2-03..05`, `EA2-07`, `EA2-08` (controles), `EA2-09` (modelo estrella) |
| IL2.4 Gráficos con *insights* | completo | completo | `EA2-06`, `EA2-09` (dashboard de 4 gráficos + Looker Studio) |
| IL3.1 Ingesta en tiempo real con APIs | parcial | **completo** | `EA3-01`, `EA3-02`, `EA3-08` (API REST real → Kafka) |
| IL3.2 Limpieza y almacenamiento en streaming | completo (dedupe parcial) | completo | `EA3-03`, `EA3-06`, `EA3-08` (watermark, dedupe, `MERGE` en Delta) |
| IL3.3 Panel para decidir | completo | completo | `EA3-04`, `EA3-07` |

### 7.5 No hecho en esta pasada

- **MinIO / capas medallion en almacenamiento de objetos** y **dbt-duckdb** (opcionales): no se agregaron. Desde oct-2025 MinIO ya no
  publica imágenes Docker ni binarios de la edición comunitaria (habría que compilarla o depender de una reconstrucción
  de terceros; ver el README de <https://github.com/minio/minio>) y agregaría otro servicio al perfil; dbt agregaría dependencias al lock. Las capas bronze/silver/gold ya se practican sobre Delta en
  `EA1-05` y `EA2-08`.
- Orquestador real (Airflow/Dagster) y datos semiestructurados/JDBC (propuestas 9 y 13 de la revisión). Los casos de arquitectura
  propios para IL1.4 (propuesta 12) se agregaron después en `EA1-06`.
- Notebooks `extras/actividad_{netflix,cartas_magic,avistamientos}`: no se reformularon.
- `docs/superpowers/` (planes y especificaciones fechados) conserva `bigdata2026` y rutas antiguas: son registro histórico.
- Kafka real en `EA3-08`: el camino con Kafka está escrito pero en esta pasada solo se ejecutó el camino sin Kafka
  (no se levantó el perfil completo para cuidar la RAM del equipo).

### 7.6 Verificación de esta pasada (4-dic-2026, MacBook M1 + OrbStack)

| Qué | Cómo | Resultado |
|---|---|---|
| Lint | `uv run ruff check .` | ✅ sin hallazgos |
| Lock | `uv lock --check` | ✅ (no se agregaron dependencias) |
| Pruebas rápidas en macOS | `uv run pytest -q` | ✅ 47 pasan, 27 omitidas (los notebooks necesitan Java 17+ y las rutas del contenedor) |
| Suite completa **dentro de la imagen del curso** (un solo contenedor, `--memory=5g`) | `pytest tests/` con `BIGDATA_OFFLINE=1` | ✅ **74/74** en 11 min 38 s: 27 notebooks (6 nuevos), estructura y scripts |
| Notebooks nuevos **con red** | ejecución individual en la imagen | ✅ `EA2-09` con el mes completo de la TLC (2 964 624 viajes, 10 s); `EA3-08` con la API del USGS en vivo (sin Kafka) |

Tiempos más largos de la suite: `EA1-05` 189 s (varias reescrituras Delta y `VACUUM`), `EA2-08` 102 s, `EA2-07` 57 s.

**Cuelgue de `EA3-04` y cambio en la prueba:** en dos corridas completas, `nbclient` quedó esperando indefinidamente
en `EA3-04` (widgets) tras ~20 notebooks en el mismo proceso, aunque el notebook pasa solo en 2-4 s y también pasa
después de `EA3-02` o `EA2-09` en la misma sesión. `tests/test_notebooks.py` ahora ejecuta cada notebook en un
subproceso con límite de 20 minutos: aísla el estado entre kernels y, si vuelve a ocurrir, la prueba falla con el
error en vez de bloquear el CI. Con ese cambio la suite completa pasó a la primera.
