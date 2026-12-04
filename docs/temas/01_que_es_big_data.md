# 01 · Qué es Big Data

## Idea central

"Big Data" no es un tamaño fijo: es la situación en la que **los datos dejan de caber en el
flujo de trabajo habitual** (una base relacional, una planilla, un solo computador) y obligan a
cambiar de herramientas, de arquitectura o de forma de trabajar.

## Las 5V

| V | Pregunta que responde | Ejemplo |
|---|---|---|
| **Volumen** | ¿Cuántos datos hay? | Millones de viajes de taxi al mes |
| **Velocidad** | ¿A qué ritmo llegan y cuán rápido hay que responder? | Lecturas de sensores cada segundo |
| **Variedad** | ¿Qué formas tienen? | Tablas, JSON, logs, texto, imágenes |
| **Veracidad** | ¿Cuánto se puede confiar en ellos? | Sensores con lecturas imposibles, duplicados |
| **Valor** | ¿Qué decisión mejoran? | Reasignar flota según demanda |

Una forma práctica de usarlas: para cada V, decir **si es un problema real en el caso** y qué
herramienta lo resuelve. Si ninguna V es un problema, probablemente no hace falta Big Data.

## Batch y streaming

- **Batch**: se procesa un conjunto acotado de datos de una vez (por ejemplo, las ventas de ayer).
  Optimiza el costo y la completitud.
- **Streaming**: se procesan eventos a medida que llegan, sobre un flujo sin fin. Optimiza la
  latencia. Introduce problemas nuevos: datos tardíos, duplicados, estado.
- Muchas soluciones reales son **híbridas** (ver arquitecturas Lambda y Kappa en `EA1/04`).

## Local y nube

El repositorio usa piezas **abiertas** que corren en Docker. En la nube existen versiones
**gestionadas** de las mismas ideas (ver [tema 08](08_cloud_para_datos.md)). Lo que se aprende
—particionar, escribir en formatos columnares, controlar duplicados— se transfiere igual.

## Cuándo NO usar Big Data

- Los datos caben con holgura en la memoria de un equipo (hoy, decenas de GB): pandas, Polars o
  DuckDB suelen ser más simples y rápidos.
- La pregunta es puntual y no se repetirá.
- El costo de operar un clúster supera el valor de la respuesta.

Ver `notebooks/extras/escala_mediana_duckdb_polars.ipynb` y `EA1/00_que_es_big_data.ipynb`.

## Para leer más (fuentes abiertas)

- Apache Spark, visión general: <https://spark.apache.org/docs/latest/>
- DuckDB, por qué un motor en proceso: <https://duckdb.org/why_duckdb>
- Google Cloud, arquitecturas de referencia de analítica: <https://cloud.google.com/architecture/data-analytics>
