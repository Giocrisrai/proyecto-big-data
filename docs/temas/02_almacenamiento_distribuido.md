# 02 · Almacenamiento distribuido: HDFS, MapReduce y almacenamiento de objetos

## HDFS y MapReduce (la base histórica)

- **HDFS** divide cada archivo en bloques grandes (128 MB por defecto) y los replica en varios
  nodos (3 copias por defecto). Un *NameNode* guarda los metadatos; los *DataNodes*, los bloques.
- **MapReduce** procesa esos bloques donde están (*data locality*): una fase `map` transforma
  cada registro, el *shuffle* agrupa por clave y una fase `reduce` agrega.
- Limitación: cada paso escribe a disco. Spark nació para mantener los datos intermedios en
  memoria y encadenar muchos pasos sin pasar por disco (ver [tema 03](03_apache_spark.md)).

## Almacenamiento de objetos (lo que se usa hoy)

En la nube el disco del clúster se reemplazó por **almacenamiento de objetos**: Google Cloud
Storage, Amazon S3, Azure Blob/ADLS. Se separa el **cómputo** (Spark, BigQuery) del
**almacenamiento** (buckets), y cada uno escala y se paga por separado.

| Concepto | HDFS | Objetos (GCS/S3) |
|---|---|---|
| Unidad | Bloque | Objeto (archivo completo) |
| Escala | Según nodos del clúster | Prácticamente ilimitada |
| Costo | Discos encendidos siempre | Por GB almacenado y por operación |
| Clases | — | Estándar, infrecuente, archivo (ciclo de vida) |

Localmente el curso usa carpetas montadas en Docker (`/home/jovyan/work`, `/warehouse`) como si
fueran un bucket. La ruta cambia (`/ruta` vs `gs://bucket/ruta`), el código no.

## Formatos de archivo

- **CSV/JSON**: legibles, pero sin tipos y lentos de leer.
- **Parquet**: columnar, comprimido, con esquema; permite leer solo las columnas necesarias.
  Es el formato por defecto de casi todo el ecosistema.
- **Formatos de tabla** (Delta, Iceberg) agregan transacciones encima de Parquet (ver [tema 07](07_tablas_y_lakehouse.md)).

## Para leer más

- Diseño de HDFS: <https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html>
- Tutorial de MapReduce: <https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html>
- Apache Parquet: <https://parquet.apache.org/docs/>
- Cloud Storage, clases y ciclo de vida: <https://cloud.google.com/storage/docs/storage-classes> y <https://cloud.google.com/storage/docs/lifecycle>
