# 11 · Casos de arquitectura y matriz de decisión

> Práctica ejecutable: [`notebooks/EA1_fundamentos/06_casos_de_arquitectura.ipynb`](../../notebooks/EA1_fundamentos/06_casos_de_arquitectura.ipynb).
> Los casos del notebook (planta de agua, fraude en retail, plataforma educativa) son **propios y ficticios**; sus cifras son inventadas.

## Idea central

Una arquitectura no se elige por el producto de moda sino por los **requerimientos**. Se declaran seis criterios, se pondera su
importancia para el caso y se comparan alternativas; lo que no se negocia (p. ej. "alertar en 30 s") se trata como **restricción dura**.

| Criterio | Pregunta |
|---|---|
| Latencia | ¿En cuánto tiempo debe haber respuesta? |
| Volumen | ¿Cuántos datos y a qué ritmo (promedio y *peak*)? |
| Variedad | ¿Cuántos formatos y fuentes hay que cruzar? |
| Costo y operación | ¿Quién lo opera y cuánto cuesta mantenerlo? |
| Reproceso | ¿Hay que recalcular el pasado y explicar decisiones antiguas? |
| Gobierno | ¿Datos personales, retención, permisos, linaje? (tema 09) |

## Arquitecturas de referencia

### Lambda
```mermaid
flowchart LR
  F[Fuentes] --> L[Log / cola]
  L --> B[Capa batch: historico, exacta]
  L --> R[Capa rapida: reciente, aproximada]
  B --> S[Capa de servicio]
  R --> S
```
Exactitud del batch más frescura del stream, al costo de **mantener dos caminos** que deben coincidir.

### Kappa
```mermaid
flowchart LR
  F[Fuentes] --> K[(Log inmutable: Kafka)]
  K --> P[Procesamiento de stream]
  P --> S[Capa de servicio]
  K -. reproceso: releer el log .-> P
```
Un solo código; exige retener el log y escribir toda la lógica como streaming.

### Data lake y lakehouse (medallón)
```mermaid
flowchart LR
  O[Origenes: CSV, JSON, APIs, logs] --> BR[Bronce: crudo]
  BR --> PL[Plata: limpio y validado]
  PL --> OR[Oro: modelos para negocio]
  G[Catalogo, linaje, permisos, time travel] -.-> BR
  G -.-> PL
  G -.-> OR
```
El lago guarda cualquier formato barato; el lakehouse suma tablas transaccionales (Delta, Iceberg). Ver tema 07.

### IoT: borde, broker, stream, lago
```mermaid
flowchart LR
  S[Sensores] --> E[Borde / gateway]
  E --> M[Broker MQTT o Kafka]
  M --> ST[Stream: ventanas y alertas]
  ST --> A[Alerta / panel]
  ST --> LG[Lago: Parquet o Delta]
  LG --> BT[Reportes y modelos batch]
```
El borde guarda y reenvía si cae la red; el stream debe tolerar datos tardíos y repetidos (tema 06).

### Plataforma de ML
```mermaid
flowchart LR
  LG[Lakehouse] --> FS[Feature store: offline y online]
  FS --> TR[Entrenamiento]
  TR --> RG[Registro de modelos]
  RG --> SV[Servicio: lote o en linea]
  SV --> MO[Monitoreo: deriva y calidad]
  MO --> TR
```
El *feature store* calcula las variables una vez y las entrega igual al entrenar y al servir (evita el desajuste entrenamiento/servicio).

## Cómo decidir

1. **Medir** los requerimientos (eventos por segundo promedio y *peak*, GB por día, formatos, latencia exigida, retención).
2. **Separar** restricciones duras de criterios deseables.
3. **Ponderar** (importancia 0-5, normalizada a pesos que suman 1) y puntuar cada alternativa: `S_a = Σ w_i · p(a,i)`.
4. **Probar la sensibilidad:** variar un peso a la vez y perturbar todos al azar; informar el margen y qué condición cambiaría la decisión.
5. **Mapear** a servicios (GCP) y a equivalentes locales, y justificar nube u on-premise (tema 08).

| Necesidad | Google Cloud | En este repositorio |
|---|---|---|
| Eventos / mensajería | Pub/Sub | Apache Kafka |
| Stream | Dataflow | Spark Structured Streaming |
| Lago y tablas | Cloud Storage, BigQuery | Parquet / Delta en `/warehouse` |
| Modelos | Vertex AI | Spark MLlib |
| Paneles | Looker Studio | Grafana, Plotly |

> La matriz **apoya** la decisión, no la reemplaza: puntajes y pesos son juicio y deben discutirse. Si el margen es estrecho, el informe debe decirlo.

## Qué debe justificar un informe de arquitectura

Requerimientos medidos con su fuente; restricciones duras; alternativas con criterios y pesos explícitos; sensibilidad;
tratamiento de datos tardíos, duplicados y reproceso; capas y formatos; gobierno; operación y costo; equivalencia nube/local; riesgos y plan B.
La lista completa con casillas está al final del notebook.

## Para leer más

- Documentación de Kafka: <https://kafka.apache.org/documentation/>
- Delta Lake: <https://docs.delta.io/>
- Structured Streaming: <https://spark.apache.org/docs/latest/streaming/>
- Arquitecturas de referencia de datos en Google Cloud: <https://cloud.google.com/architecture>
