# 03 · Apache Spark: arquitectura y DataFrames

## Piezas

- **Driver**: el proceso que ejecuta tu programa (el notebook) y planifica el trabajo.
- **Executors**: procesos que ejecutan tareas en paralelo sobre particiones de los datos.
- **Cluster manager**: reparte recursos (Standalone, YARN, Kubernetes). En el curso se usa
  `local[*]`: driver y executors en el mismo contenedor, un hilo por núcleo.
- **SparkSession**: el punto de entrada (`spark`) a DataFrames, SQL y streaming.

## Evaluación perezosa

Las **transformaciones** (`select`, `filter`, `groupBy`, `join`) solo construyen un plan.
Las **acciones** (`count`, `show`, `write`) lo ejecutan. Antes de ejecutar, el optimizador
*Catalyst* reordena y simplifica el plan (`df.explain()` lo muestra).

## RDD y DataFrame

- El **RDD** es la abstracción original: colecciones distribuidas de objetos sin esquema.
  Sigue existiendo en Spark clásico, pero **no está disponible en Spark Connect**.
- El **DataFrame** tiene esquema y pasa por el optimizador: es la API recomendada.

## Particiones y *shuffle*

Cada DataFrame se divide en particiones. Las operaciones que agrupan o unen por clave
(`groupBy`, `join`) mueven datos entre executors (*shuffle*), que es lo más costoso.
`spark.sql.shuffle.partitions` controla cuántas particiones salen de un shuffle (el curso
usa valores bajos porque trabaja en un solo equipo).

## Spark 4 en este curso

- **ANSI SQL activo por defecto**: un `CAST('abc' AS INT)` falla en vez de devolver `NULL`;
  para tolerar errores se usa `try_cast`.
- **Arrow por defecto** para pasar datos entre la JVM y pandas.
- Spark 4.2.1 está fijado porque es la línea más nueva soportada por Delta Lake.

## Para leer más

- Guía de inicio rápido: <https://spark.apache.org/docs/latest/quick-start.html>
- Guía de SQL y DataFrames: <https://spark.apache.org/docs/latest/sql-programming-guide.html>
- Visión general de clúster: <https://spark.apache.org/docs/latest/cluster-overview.html>
- Spark Connect: <https://spark.apache.org/docs/latest/spark-connect-overview.html>
- API de PySpark: <https://spark.apache.org/docs/latest/api/python/index.html>
