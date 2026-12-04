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
3. **Puntuar con una rúbrica**, no a ojo: cada nivel 1-5 describe algo observable y el puntaje se **deriva** de propiedades declaradas de la arquitectura (ver abajo).
4. **Ponderar** (importancia 0-5, normalizada a pesos que suman 1): `S_a = Σ w_i · p(a,i)`. Las restricciones duras se expresan en la misma rúbrica (30 s → latencia ≥ 4; 800 ms → latencia 5) y descartan, no restan.
5. **Probar la sensibilidad:** variar un peso a la vez y perturbar todos al azar; informar el margen, la robustez y qué condición cambiaría la decisión. Si el margen es menor que el **umbral de empate** (`max w_i`: el efecto de mover un nivel en el criterio más pesado), es un **empate técnico**.
6. **Mapear** a servicios (GCP) y a equivalentes locales, y justificar nube u on-premise (tema 08).

| Necesidad | Google Cloud | En este repositorio |
|---|---|---|
| Eventos / mensajería | Pub/Sub | Apache Kafka |
| Stream | Dataflow | Spark Structured Streaming |
| Lago y tablas | Cloud Storage, BigQuery | Parquet / Delta en `/warehouse` |
| Modelos | Vertex AI | Spark MLlib |
| Paneles | Looker Studio | Grafana, Plotly |

### Rúbrica de puntajes (resumen)

Cada puntaje sale de una regla sobre **propiedades declaradas** (`PROPIEDADES` en el notebook), aplicada por `puntajes_desde_propiedades()`.
Así se discute un hecho ("¿Kappa guarda el histórico en el broker?") y no un número suelto, y nadie puede "ajustar" un puntaje sin cambiar, a la vista, una propiedad.

| Criterio | 5 | 3 | 1 | Regla |
|---|---|---|---|---|
| Latencia | < 1 s de punta a punta, evento por evento | ≤ 15 min (micro-lotes) | > 6 h (lote nocturno) | umbrales 1 s / 30 s / 15 min / 6 h |
| Volumen | cómputo distribuido + buffer de *peaks* + almacenamiento que crece sin cómputo | cómputo distribuido sin lo demás | un nodo, sin buffer | 1 + 2·distribuido + buffer + almacenamiento separado |
| Variedad | tabular + semiestructurado + no estructurado, esquema evolutivo y catálogo | 3 familias, o 2 + una práctica | 1 familia | familias + esquema evolutivo + catálogo |
| Costo y operación | un código, nada encendido 24x7 | un código, 2 servicios 24x7 | dos códigos para la misma lógica | 5 − 2·(códigos − 1) − servicios 24x7 − 1 si **el caso** obliga a retener > 1 TB en el log |
| Reproceso | crudo completo + **mismo código** + versiones de tabla | crudo completo pero otro código | no se guarda el crudo | crudo (1/2/3) + mismo código + versiones |
| Gobierno | catálogo con linaje + acceso fino + versiones + el dato en un solo lugar | 2 de esas 4 | ninguna | 1 + una por práctica |

Resultado en los tres casos ficticios: la plataforma educativa da una decisión clara (lakehouse, margen 0,48); la planta de agua
(IoT sobre Lambda y Kappa, 0,11) y el fraude en retail (Lambda sobre Kappa, 0,08) son **empates técnicos**. En un empate la decisión
la define otro factor que hay que nombrar en el informe (la red que se cae en la planta, la capacidad del equipo para sostener dos códigos en el retail).

> La matriz **apoya** la decisión, no la reemplaza: propiedades, umbrales y pesos son juicio y deben discutirse. Si el margen es estrecho, el informe debe decirlo.

## Qué debe justificar un informe de arquitectura

Requerimientos medidos con su fuente; restricciones duras; alternativas con criterios y pesos explícitos; sensibilidad;
tratamiento de datos tardíos, duplicados y reproceso; capas y formatos; gobierno; operación y costo; equivalencia nube/local; riesgos y plan B.
La lista completa con casillas está al final del notebook.

## Para leer más

- Documentación de Kafka: <https://kafka.apache.org/documentation/>
- Delta Lake: <https://docs.delta.io/>
- Structured Streaming: <https://spark.apache.org/docs/latest/streaming/>
- Arquitecturas de referencia de datos en Google Cloud: <https://cloud.google.com/architecture>
