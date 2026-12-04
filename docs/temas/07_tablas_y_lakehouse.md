# 07 · Tablas, catálogos y lakehouse (Hive, Delta, Iceberg)

## Del archivo a la tabla

Una carpeta de Parquet no es una tabla: no tiene nombre, ni historial, ni garantías si dos
procesos escriben a la vez. Hacen falta dos cosas:

1. Un **catálogo** que diga "la tabla `ventas` está en tal ruta con tal esquema".
   El clásico es el **Hive Metastore**; hoy también Unity Catalog, AWS Glue, BigLake o un
   catálogo REST de Iceberg.
2. Un **formato de tabla** que agregue un registro de transacciones sobre los Parquet:
   **Delta Lake**, **Apache Iceberg** o **Apache Hudi**.

## Lo que aporta un formato de tabla

- Transacciones **ACID**: `UPDATE`, `DELETE`, `MERGE INTO` sin dejar datos a medias.
- **Historial y time travel**: leer la tabla como estaba en una versión o fecha.
- **Control de esquema**: rechaza columnas inesperadas; la evolución es explícita.
- **Restricciones** (`CHECK`, `NOT NULL`) que protegen la calidad.
- Mantenimiento: `OPTIMIZE` (compactar), `VACUUM` (borrar archivos que ya no se usan).

## Data lake, data warehouse y lakehouse

| | Data lake | Data warehouse | Lakehouse |
|---|---|---|---|
| Datos | Archivos crudos de cualquier tipo | Tablas modeladas | Tablas abiertas sobre archivos |
| Esquema | Al leer | Al escribir | Al escribir, evolucionable |
| Ejemplo nube | Cloud Storage | BigQuery | BigLake / Databricks |

## Capas *medallion*

- **Bronze**: datos tal como llegaron (con su fecha de ingesta).
- **Silver**: limpios, tipados, sin duplicados.
- **Gold**: agregados o modelados para el consumo (dashboards, modelos).

## Para leer más

- Delta Lake: <https://docs.delta.io/latest/index.html>
- Delta, *time travel* e historial: <https://docs.delta.io/latest/delta-batch.html#query-an-older-snapshot-of-a-table-time-travel>
- Delta, restricciones: <https://docs.delta.io/latest/delta-constraints.html>
- Apache Iceberg: <https://iceberg.apache.org/docs/latest/>
- Apache Hive: <https://hive.apache.org/>
- BigLake: <https://cloud.google.com/biglake>
