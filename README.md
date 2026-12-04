# Repositorio de Practica - Big Data (BIY7131)

> **English summary.** Practice repository for the Big Data course (BIY7131) at Duoc UC: PySpark, Kafka and Hive running on Docker. The rest of this document is in Spanish.

![DUOC UC](https://img.shields.io/badge/DUOC_UC-BIY7131-003DA5?style=flat-square)
![Semestre](https://img.shields.io/badge/Semestre-2027--1-green?style=flat-square)
![PySpark](https://img.shields.io/badge/PySpark-4.2-E25A1C?style=flat-square&logo=apachespark&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![Kafka](https://img.shields.io/badge/Apache_Kafka-4.4_(KRaft)-231F20?style=flat-square&logo=apachekafka&logoColor=white)
![Hive](https://img.shields.io/badge/Apache_Hive-4.2-FDEE21?style=flat-square&logo=apachehive&logoColor=black)
![Grafana](https://img.shields.io/badge/Grafana-13.3-F46800?style=flat-square&logo=grafana&logoColor=white)

## Descripcion

Repositorio de practica para la asignatura **Big Data (BIY7131)** de DUOC UC. Contiene un entorno Docker completamente configurado con Apache Spark, Kafka y Hive, junto con notebooks de Jupyter organizados por Experiencia de Aprendizaje (EA), datasets de ejemplo y material teorico.

Esta pensado para que cada estudiante haga **fork** del repositorio, lo clone en su equipo y trabaje localmente con Docker, sin necesidad de instalar dependencias adicionales.

---

## Inicio Rapido

```bash
# 1. Haz fork del repositorio en GitHub (boton "Fork" arriba a la derecha)

# 2. Clona TU fork (reemplaza TU_USUARIO con tu nombre de usuario de GitHub)
git clone https://github.com/TU_USUARIO/proyecto-big-data.git
cd proyecto-big-data

# 3. Copia el archivo de configuracion
cp .env.example .env

# 4. Levanta el entorno basico (Jupyter + Spark)
docker compose --profile basico up -d

# 5. Abre JupyterLab en tu navegador
#    http://localhost:8888?token=bigdata2026
```

> La primera vez Docker descargara las imagenes (~3 GB). Esto puede tardar varios minutos segun tu conexion a internet.

---

## Requisitos

| Requisito | Minimo | Recomendado |
|-----------|--------|-------------|
| **Docker Desktop** | 4.0+ | Ultima version |
| **Git** | 2.30+ | Ultima version |
| **RAM disponible** | 4 GB | 8 GB |
| **Espacio en disco** | ~5 GB | ~8 GB |
| **Sistema operativo** | Windows 10+, macOS 12+, Linux | - |

> Para instrucciones detalladas de instalacion paso a paso, consulta [GUIA_INSTALACION.md](GUIA_INSTALACION.md).

---

## Estructura del Repositorio

```
proyecto-big-data/
├── docker-compose.yml              # Orquestacion de servicios
├── .env.example                    # Variables de entorno (copiar a .env)
├── docker/
│   └── jupyter-spark/
│       ├── Dockerfile              # Imagen personalizada de Jupyter + Spark
│       └── requirements.txt        # Dependencias Python
├── notebooks/                      # Notebooks del alumno (con celdas para completar)
│   ├── EA1_fundamentos/            # Experiencia de Aprendizaje 1
│   ├── EA2_etl_batch/              # Experiencia de Aprendizaje 2
│   ├── EA3_tiempo_real/            # Experiencia de Aprendizaje 3
│   └── extras/                     # Actividades complementarias
├── datos/                          # Datasets de ejemplo (origen y licencias en datos/README.md)
│   ├── flights.csv
│   ├── sales.csv
│   ├── stores.csv
│   ├── netflix_titles.csv
│   ├── ufo_sightings.xlsx
│   ├── cartas_magic.csv
│   └── streaming/                  # Datos generados para streaming
│       ├── transacciones_1000.jsonl
│       ├── logs_1000.jsonl
│       ├── iot_1000.jsonl
│       ├── iot_dirty_500.jsonl      # Con anomalias intencionales
│       ├── clickstream_1000.jsonl
│       ├── stock_1000.jsonl
│       └── social_1000.jsonl
├── scripts/
│   ├── verificar_entorno.py        # Verificacion del entorno
│   ├── generar_datos_streaming.py  # Generador de datos en tiempo real
│   ├── streaming_a_postgres.py     # Job Spark: Kafka -> Postgres (Grafana)
│   ├── iniciar_dashboard_vivo.sh   # Arranque automatico del pipeline (Linux/Mac)
│   ├── iniciar_dashboard_vivo.bat  # Arranque automatico del pipeline (Windows)
│   ├── detener_dashboard_vivo.sh   # Detiene Spark + generador (Linux/Mac)
│   ├── detener_dashboard_vivo.bat  # Detiene Spark + generador (Windows)
│   ├── reset_entorno.sh            # Reset del entorno (Linux/Mac)
│   └── reset_entorno.bat           # Reset del entorno (Windows)
├── docs/
│   ├── temas/                      # Apuntes propios por tema (Markdown)
│   ├── guias/                      # Guias adicionales
│   └── referencias/                # Mapeo de labs Google Skills Boost
├── README.md                       # Este archivo
└── GUIA_INSTALACION.md             # Guia detallada de instalacion
```

---

## Guia por Experiencia de Aprendizaje

### Demo guiada: servicios locales vs nube (recomendado para empezar)

El notebook `notebooks/DEMO_servicios_vs_nube.ipynb` recorre los 4 servicios del
entorno (Spark, Kafka, Spark Structured Streaming y Hive) *funcionando*, y conecta
cada uno con su equivalente gestionado en la nube (Dataproc, Pub/Sub, Dataflow,
Glue/BigQuery, etc.). Ideal para la primera clase, para que los alumnos entiendan
qué hace cada pieza y el paralelo con AWS/Azure/GCP. Requiere el perfil `completo`.

### EA1: Fundamentos de Big Data (perfil `basico`)

| # | Notebook | Descripcion |
|---|----------|-------------|
| 01 | `introduccion_spark.ipynb` | Primeros pasos con Apache Spark y PySpark |
| 02 | `rdds_basico.ipynb` | Resilient Distributed Datasets (RDDs) |
| 03 | `dataframes_intro.ipynb` | Introduccion a DataFrames de Spark |
| 04 | `arquitecturas_bigdata.ipynb` | Arquitecturas Lambda, Kappa y componentes |

```bash
# Perfil necesario
docker compose --profile basico up -d
```

### EA2: ETL y Procesamiento Batch (perfil `basico`)

| # | Notebook | Descripcion | Perfil |
|---|----------|-------------|--------|
| 01 | `ingesta_datos.ipynb` | Carga de datos desde diversas fuentes | basico |
| 02 | `transformacion_limpieza.ipynb` | Limpieza y transformacion de datos | basico |
| 03 | `spark_sql.ipynb` | Consultas SQL sobre DataFrames | basico |
| 04 | `hive_metastore.ipynb` | Hive Metastore (embebido) y tablas persistentes | basico |
| 05 | `machine_learning_spark.ipynb` | Machine Learning con Spark MLlib | basico |
| 06 | `visualizacion_datos.ipynb` | Visualizacion con Matplotlib, Seaborn y Plotly | basico |
| 07 | `lakehouse_delta.ipynb` | Lakehouse con Delta Lake: ACID, MERGE, time travel | basico |

```bash
# Todos los notebooks de EA2 corren con el perfil basico
# (el notebook 04 usa el metastore Hive embebido de Spark, no requiere el servicio externo)
docker compose --profile basico up -d
```

### EA3: Procesamiento en Tiempo Real (perfil `completo`)

| # | Notebook | Descripcion | Perfil |
|---|----------|-------------|--------|
| 01 | `kafka_introduccion.ipynb` | Introduccion a Apache Kafka | completo |
| 02 | `ingesta_tiempo_real.ipynb` | Ingesta de datos en tiempo real con Kafka | completo |
| 03 | `spark_structured_streaming.ipynb` | Spark Structured Streaming | completo |
| 04 | `dashboard_tiempo_real.ipynb` | Dashboard interactivo con ipywidgets | **basico** |
| 05 | `streaming_sin_kafka.ipynb` | Streaming offline desde JSONL (sin Kafka) | **basico** |
| 06 | `watermarks_y_windows.ipynb` | Watermarks y ventanas (explicacion visual) | **basico** |
| 07 | `observabilidad_grafana.ipynb` | Observabilidad con Grafana + simil cloud | completo |

```bash
# Para notebooks 01-03 y 07 (con Kafka / Grafana)
docker compose --profile completo up -d

# Para notebooks 04-06 (sin Kafka)
docker compose --profile basico up -d
```

### Actividades Extras

| Notebook | Dataset | Descripcion |
|----------|---------|-------------|
| `actividad_vuelos.ipynb` | `flights.csv` | Analisis de datos de vuelos |
| `actividad_ventas.ipynb` | `sales.csv`, `stores.csv` | Analisis de ventas por tienda |
| `actividad_netflix.ipynb` | `netflix_titles.csv` | Analisis del catalogo de Netflix |
| `actividad_avistamientos.ipynb` | `ufo_sightings.xlsx` | Analisis de avistamientos OVNI |
| `actividad_cartas_magic.ipynb` | `cartas_magic.csv` | Analisis de cartas Magic: The Gathering |
| `escala_mediana_duckdb_polars.ipynb` | `sales.csv`, `stores.csv` | Misma consulta en pandas, Polars, DuckDB y Spark: cuando NO hace falta un cluster |

---

## Generacion de Datos Sinteticos (batch y streaming)

El script `scripts/generar_datos_streaming.py` permite simular tus propios datos
de practica en dos modos:

```bash
# BATCH: generar un archivo (JSONL o CSV) — sirve para EA1/EA2 con perfil basico
docker exec bigdata-jupyter python /home/jovyan/scripts/generar_datos_streaming.py \
  --tipo transacciones --archivo /home/jovyan/datos/streaming/mis_ventas.jsonl --cantidad 1000

# STREAMING: enviar eventos en vivo a Kafka — requiere perfil completo (EA3)
docker exec bigdata-jupyter python /home/jovyan/scripts/generar_datos_streaming.py \
  --tipo transacciones --velocidad 5 --duracion 600 --topic transacciones
```

Tipos disponibles: `transacciones`, `logs`, `iot` (batch y streaming),
`clickstream`, `stock`, `social` (solo batch). Con `--calidad baja` se generan
datos sucios (nulos y anomalias) para practicar limpieza.

> Guia completa con ejemplos, lectura con Spark y pipeline hacia Grafana:
> [docs/guias/generacion_datos_sinteticos.md](docs/guias/generacion_datos_sinteticos.md)
>
> Arranque rapido del dashboard en vivo:
> ```bash
> ./scripts/iniciar_dashboard_vivo.sh        # Linux/Mac
> scripts\iniciar_dashboard_vivo.bat         # Windows
> ```

---

## Comandos Utiles

```bash
# Levantar perfil basico (Jupyter + Spark)
docker compose --profile basico up -d

# Levantar perfil completo (+ Kafka + Hive)
docker compose --profile completo up -d

# Ver estado de los contenedores
docker compose ps

# Ver logs de un servicio especifico
docker compose logs -f jupyter-spark
docker compose logs -f kafka

# Detener todos los servicios
docker compose --profile completo down

# Detener y eliminar volumenes (borra datos persistentes)
docker compose --profile completo down -v

# Reiniciar un servicio especifico
docker compose restart jupyter-spark

# Reconstruir la imagen de Jupyter (tras cambios en Dockerfile)
docker compose build jupyter-spark
```

---

## Puertos y URLs

| Servicio | Puerto | URL | Perfil |
|----------|--------|-----|--------|
| **JupyterLab** | 8888 | http://localhost:8888?token=bigdata2026 | basico, completo |
| **Spark UI** | 4040 | http://localhost:4040 | basico, completo |
| **Kafka** | 9092 | `localhost:9092` (broker) | completo |
| **Hive Metastore** | 9083 | `thrift://localhost:9083` | completo |
| **HiveServer2** | 10000 | `jdbc:hive2://localhost:10000` | completo |
| **HiveServer2 Web UI** | 10002 | http://localhost:10002 | completo |
| **Grafana** | 3000 | http://localhost:3000 (acceso anonimo de lectura) | completo |
| **Prometheus** | 9090 | http://localhost:9090 | completo |

> Si el puerto 3000 ya esta en uso en tu equipo, cambia `GRAFANA_PORT` en `.env`
> (por ejemplo `GRAFANA_PORT=3001`) y reinicia: `docker compose --profile completo up -d`.

---

## Observabilidad con Grafana (servicios locales vs nube)

El perfil `completo` incluye un stack de observabilidad para **ver los servicios
funcionando en tiempo real** y entender su equivalente gestionado en la nube:

- **Prometheus** + **cAdvisor** + **kafka-exporter** recolectan métricas técnicas.
- **Grafana** las visualiza en dos dashboards pre-armados (carpeta *Big Data*):
  - **🩺 Infraestructura:** salud de servicios, CPU/RAM, velocidad de ingesta Kafka, lag.
  - **📊 Negocio en vivo:** KPIs, throughput, comparación por región, tabla de lotes.
    Cada sección del dashboard indica el **tipo de panel** (Stat, Time series, Bar gauge, Pie chart, Table).

Cada dashboard incluye un panel con el **símil cloud** (Cloud Monitoring /
CloudWatch / Azure Monitor; Pub-Sub / Kinesis / Event Hubs; BigQuery / Redshift /
Synapse; Dataflow / Stream Analytics).

Para alimentar el dashboard de negocio, ejecuta el script automatizado:

```bash
# Inicia Spark Streaming + generador de transacciones (1 hora, 5 tx/s)
./scripts/iniciar_dashboard_vivo.sh

# O con parámetros: duración (seg) y velocidad (tx/s)
./scripts/iniciar_dashboard_vivo.sh 1800 10
```

También puedes seguir el notebook `notebooks/EA3_tiempo_real/07_observabilidad_grafana.ipynb`.

> **Recursos:** el perfil completo con observabilidad usa ~5-6 GB. Si Docker va
> justo, sube la memoria (con Colima: `colima stop && colima start --cpu 4 --memory 10`).
>
> **Entornos ya instalados:** la base `analytics` (que usa Grafana) se crea sola
> en una instalación limpia. Si ya tenías el entorno, créala una vez con:
> ```bash
> docker exec bigdata-postgres psql -U hive -d metastore -c "CREATE DATABASE analytics"
> docker exec bigdata-postgres psql -U hive -d analytics -c "CREATE TABLE IF NOT EXISTS ventas_agg (region TEXT, n_tx BIGINT, monto_total BIGINT, actualizado_en TIMESTAMP DEFAULT now());"
> ```

---

## Material Teorico

Apuntes propios por tema en [`docs/temas/`](docs/temas/README.md), cada uno con enlaces a la
documentacion oficial y abierta (Spark, Kafka, Delta Lake, Google Cloud, etc.):

| # | Tema |
|---|------|
| 01 | [Que es Big Data](docs/temas/01_que_es_big_data.md) |
| 02 | [Almacenamiento distribuido: HDFS, MapReduce y objetos](docs/temas/02_almacenamiento_distribuido.md) |
| 03 | [Apache Spark: arquitectura y DataFrames](docs/temas/03_apache_spark.md) |
| 04 | [Spark SQL, modelado dimensional y MLlib](docs/temas/04_spark_sql_modelado_mllib.md) |
| 05 | [Apache Kafka](docs/temas/05_apache_kafka.md) |
| 06 | [Spark Structured Streaming](docs/temas/06_structured_streaming.md) |
| 07 | [Tablas, catalogos y lakehouse](docs/temas/07_tablas_y_lakehouse.md) |
| 08 | [Cloud computing para datos](docs/temas/08_cloud_para_datos.md) |
| 09 | [Gobierno de datos y ciclo de vida](docs/temas/09_gobierno_y_ciclo_de_vida.md) |
| 10 | [Visualizacion y paneles de control](docs/temas/10_visualizacion_y_paneles.md) |

Guias adicionales en `docs/guias/`:

- [`guia_visualizacion.pdf`](docs/guias/guia_visualizacion.pdf) - *Guia de visualizacion de datos*, Generalitat de Cataluna (2019), licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [`uv_gestor_paquetes.md`](docs/guias/uv_gestor_paquetes.md) - gestor de paquetes Python ultrarapido (Astral)
- [`generacion_datos_sinteticos.md`](docs/guias/generacion_datos_sinteticos.md) - como simular datos batch (archivos) y streaming (Kafka)
- Para desplegar Spark en Google Cloud, la referencia es la documentacion oficial de [Dataproc](https://cloud.google.com/dataproc/docs/quickstarts) y los labs de [`docs/referencias/labs_google_skillsboost.md`](docs/referencias/labs_google_skillsboost.md)

El origen y la licencia de cada dataset estan en [`datos/README.md`](datos/README.md).

---

## Solucion de Problemas

### Docker no inicia en Windows

1. Verifica que WSL2 esta instalado: `wsl --status`
2. Habilita la virtualizacion en la BIOS (VT-x / AMD-V)
3. En Docker Desktop: Settings > General > "Use the WSL 2 based engine" debe estar activado

### Conflicto de puertos

Si el puerto 8888 u otro esta en uso:

```bash
# Edita .env y cambia el puerto
JUPYTER_PORT=8889

# Reinicia los servicios
docker compose --profile basico down
docker compose --profile basico up -d
```

### Problemas de memoria / servicios se reinician

```bash
# Verifica el uso de memoria
docker stats

# Ajusta la memoria del worker en .env
SPARK_WORKER_MEMORY=1g
```

En Docker Desktop: Settings > Resources > Memory, asigna al menos **4 GB** para el perfil basico y **6 GB** para el completo.

### Kafka no conecta

1. Verifica que estas usando el perfil **completo**: `docker compose --profile completo up -d`
2. Espera ~1 minuto tras levantar los servicios para que Kafka se inicialice
3. Comprueba los logs: `docker compose logs kafka`
4. Kafka 4 corre en modo **KRaft** (sin ZooKeeper): no hay un servicio `zookeeper` que revisar

### Hive no responde

1. Espera ~2 minutos tras levantar el perfil completo
2. Verifica que PostgreSQL esta corriendo: `docker compose ps postgres`
3. Revisa los logs: `docker compose logs hive-metastore`

### JupyterLab no carga o da error 403

1. Asegurate de incluir el token en la URL: `http://localhost:8888?token=bigdata2026`
2. Si cambiaste el token en `.env`, usa el nuevo valor
3. Limpia la cache del navegador o abre en ventana de incognito

---

## Verificacion del Entorno

Dentro de JupyterLab, abre un notebook nuevo y ejecuta:

```python
%run /home/jovyan/scripts/verificar_entorno.py
```

Este script verifica:
- Python >= 3.11
- PySpark instalado y funcional (Spark >= 4.2; la imagen fija Spark 4.2.1)
- Librerias Python (pandas, pyarrow, numpy, matplotlib, seaborn, openpyxl, plotly)
- Datasets accesibles
- Lectura de CSV y Parquet con Spark
- Conexion a Kafka (perfil completo)
- Conexion a Hive Metastore (perfil completo)

Las verificaciones de Kafka y Hive solo pasaran si estas usando el perfil **completo**.

---

## Pruebas y CI (para docentes)

```bash
uv sync                          # entorno local (Python >= 3.11.5)
uv run ruff check .              # estilo
uv run pytest -m "not notebooks" # pruebas de scripts (segundos, sin Java)
uv run pytest -m notebooks       # ejecuta los notebooks sin servicios (requiere Java 17+ y rutas /home/jovyan)
```

GitHub Actions (`.github/workflows/ci.yml`) corre lo mismo en cada push y PR.
Las versiones vigentes y el porque de cada cambio estan en
[docs/ACTUALIZACION_2027-1.md](docs/ACTUALIZACION_2027-1.md).

---

## Soluciones (para docentes)

Las versiones resueltas de todos los notebooks estan en el branch **`soluciones`**:

```bash
# Ver las soluciones (no necesario para alumnos)
git checkout soluciones
# Volver a main
git checkout main
```

> **Nota para alumnos:** Intenta resolver los ejercicios por tu cuenta antes de consultar las soluciones.

---

## Contribuir

Este repositorio esta pensado para que cada estudiante trabaje en su propio **fork**:

1. **No hagas Pull Requests** al repositorio original (a menos que el docente lo indique)
2. Trabaja en tu fork haciendo commits regulares
3. Si el repositorio original se actualiza, sincroniza tu fork:

```bash
# Agregar el repositorio original como remote (solo la primera vez)
git remote add upstream https://github.com/Giocrisrai/proyecto-big-data.git

# Traer cambios del original
git fetch upstream
git merge upstream/main
```

---

<p align="center">
  <strong>DUOC UC</strong> | Big Data (BIY7131) | Semestre 2027-1
</p>
