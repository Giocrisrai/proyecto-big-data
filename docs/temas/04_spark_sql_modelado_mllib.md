# 04 · Spark SQL, modelado dimensional y MLlib

## Spark SQL

Cualquier DataFrame se puede registrar como vista (`createOrReplaceTempView`) y consultar con
SQL estándar: `JOIN`, subconsultas, `WITH` (CTE) y funciones de ventana
(`ROW_NUMBER`, `LAG`, `SUM OVER`). SQL y la API de DataFrame producen el mismo plan.

## Modelado dimensional (estrella)

Un *data warehouse* organiza los datos para responder preguntas de negocio rápido:

- **Tabla de hechos**: un registro por evento medible (un viaje, una venta) con métricas
  numéricas y claves hacia las dimensiones.
- **Dimensiones**: el contexto del hecho (fecha, lugar, producto, tipo de pago), con atributos
  descriptivos para filtrar y agrupar.
- **Grano**: qué representa exactamente una fila de la tabla de hechos. Se define primero.

Ventaja: las consultas siempre siguen el mismo patrón (hechos ⨝ dimensiones, filtrar, agrupar),
fácil de optimizar y de conectar a una herramienta de BI. En BigQuery el mismo diseño se
complementa con particionado por fecha y *clustering*.

## MLlib

`pyspark.ml` organiza el aprendizaje automático en **pipelines**: transformadores
(`StringIndexer`, `VectorAssembler`) y estimadores (`DecisionTreeClassifier`, `LinearRegression`)
que se encadenan y se entrenan sobre DataFrames. Equivalente gestionado: BigQuery ML o Vertex AI.

## Para leer más

- Spark SQL, referencia: <https://spark.apache.org/docs/latest/sql-ref.html>
- Funciones de ventana: <https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-window.html>
- MLlib: <https://spark.apache.org/docs/latest/ml-guide.html>
- BigQuery, particionado y clustering: <https://cloud.google.com/bigquery/docs/partitioned-tables> y <https://cloud.google.com/bigquery/docs/clustered-tables>
- DuckDB SQL: <https://duckdb.org/docs/stable/sql/introduction>
