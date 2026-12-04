# 06 · Spark Structured Streaming

## Modelo

Un stream se trata como una **tabla que crece sin fin**. Se escribe la misma consulta que en
batch (`readStream` en vez de `read`, `writeStream` en vez de `write`) y Spark la ejecuta de
forma incremental en *micro-batches*.

## Fuentes y destinos

- Fuentes: Kafka, archivos que aparecen en una carpeta (JSON, CSV, Parquet), `rate` para pruebas.
- Destinos: archivos, Kafka, consola, memoria, Delta, y `foreachBatch` para cualquier otro
  (por ejemplo un `MERGE` o una base de datos).

## Tiempo de evento, ventanas y watermark

- **Tiempo de evento**: cuándo ocurrió el hecho (campo del mensaje), no cuándo llegó.
- **Ventanas**: fijas (`window(ts, "5 minutes")`) o deslizantes (`window(ts, "10 minutes", "5 minutes")`).
- **Watermark** (`withWatermark("ts", "10 minutes")`): cuánto retraso se tolera. Permite cerrar
  ventanas y liberar estado; los eventos más tardíos se descartan.

## Duplicados e idempotencia

- `dropDuplicatesWithinWatermark(["id"])` elimina duplicados dentro del margen del watermark
  sin guardar estado para siempre.
- El **checkpoint** guarda qué se procesó; al reiniciar, el stream continúa donde quedó.
- Con `foreachBatch` + `MERGE` en Delta, reprocesar un micro-batch no duplica filas.

## Equivalentes gestionados

Google Dataflow (Apache Beam), Amazon Kinesis Data Analytics / Managed Flink, Azure Stream Analytics.

## Para leer más

- Guía de Structured Streaming: <https://spark.apache.org/docs/latest/streaming/index.html>
- Integración con Kafka: <https://spark.apache.org/docs/latest/streaming/structured-streaming-kafka-integration.html>
- Delta como fuente y destino de streaming: <https://docs.delta.io/latest/delta-streaming.html>
- Dataflow, ventanas y marcas de agua: <https://cloud.google.com/dataflow/docs/concepts/streaming-pipelines>
