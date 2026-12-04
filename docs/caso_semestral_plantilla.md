# Plantilla de caso semestral (material de práctica)

Esta plantilla propone desarrollar **un mismo caso durante todo el semestre**, en parejas, de modo que cada
entrega reutilice y mejore la anterior. Es material propio del repositorio para practicar: **las instrucciones,
plazos y criterios oficiales de cada evaluación son los que entrega el docente en clase**.

El cuaderno de trabajo que acompaña esta guía es
[`notebooks/proyecto/caso_semestral_plantilla.ipynb`](../notebooks/proyecto/caso_semestral_plantilla.ipynb).

---

## 1. Elegir el caso

Un buen caso tiene:

- Una **decisión** concreta que mejorar (no "analizar datos", sino "decidir dónde reforzar la flota", "cuándo
  alertar a una comuna", "qué stock reponer").
- Una **fuente batch** pública con historia (varios meses o años de archivos).
- Una **fuente en tiempo real** (API REST, WebSocket o un generador sintético que la imite).
- Al menos un tema de **gobierno**: datos personales, retención, calidad dudosa o varias fuentes que no calzan.

Fuentes abiertas que funcionan bien:

| Fuente | Tipo | Enlace | Usada en |
|---|---|---|---|
| Viajes de taxi NYC (TLC) | Batch, Parquet mensual | <https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page> | `EA2/09` |
| Sismos USGS | API REST (GeoJSON) | <https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php> | `EA3/08` |
| Open-Meteo (clima) | API REST, sin clave | <https://open-meteo.com/en/docs> | — |
| Bicicletas compartidas (estándar GBFS) | API REST en tiempo real | <https://github.com/MobilityData/gbfs> | — |
| Portal de datos abiertos de Chile | Batch (CSV, XLSX) | <https://datos.gob.cl/> | — |
| Generador del curso | Batch y Kafka, sintético | `scripts/generar_datos_streaming.py` | `EA3/01-07` |

Revisa siempre la **licencia** de la fuente y anótala en el informe (ver `datos/README.md` como ejemplo).

---

## 2. Entregas del caso

Cada entrega agrega una capa. Las semanas son orientativas y siguen el orden de las unidades del curso.

### Entrega 1 — Diseño (unidad 1, semanas 3 a 5)

| Sección | Qué debe mostrar | Apoyo en el repo |
|---|---|---|
| Por qué es Big Data | Qué V es un problema real, con cifras; comparación con un enfoque tradicional | `EA1/00`, tema 01 |
| Herramientas | Qué usar **y qué no usar**, con criterio (costo, equipo, latencia) | `EA1/04`, tema 08, extra DuckDB/Polars |
| Gobierno y ciclo de vida | Dueños, clasificación, retención, calidad, datos personales, etapas del ciclo | `EA1/05`, tema 09 |
| Arquitectura | Diagrama de referencia; batch, tiempo real o híbrido; equivalencia local ↔ nube | `EA1/04`, `DEMO_servicios_vs_nube` |

### Entrega 2 — Pipeline batch (unidad 2, semanas 8 a 12)

| Sección | Qué debe mostrar | Apoyo en el repo |
|---|---|---|
| Conexión e ingesta | Lectura de la fuente con esquema explícito; zona de aterrizaje | `EA2/01`, `EA2/08` |
| Almacenamiento | Capas bronze / silver / gold en formato abierto | `EA2/07` |
| Limpieza y modelo final | Reglas de calidad con nombre, modelo para el consumo | `EA2/02`, `EA2/09` |
| Panel | 4 gráficos que respondan la decisión | `EA2/06`, `EA2/09` |
| Controles | Errores, duplicados, registro de ejecución, validación, trazabilidad, reproceso por fecha | `EA2/08` |

### Entrega 3 — Tiempo real (unidad 3, semanas 14 a 17)

| Sección | Qué debe mostrar | Apoyo en el repo |
|---|---|---|
| Ingesta | Productor desde API hacia Kafka; justificación REST vs WebSocket | `EA3/01`, `EA3/08` |
| Procesamiento | Limpieza, watermark, deduplicación y escritura idempotente | `EA3/03`, `EA3/06`, `EA3/08` |
| Panel en vivo | Indicadores que se actualizan y muestran su frescura | `EA3/04`, `EA3/07` |
| Controles y ciclo de vida | Los de la entrega 2, aplicados al flujo continuo; qué se guarda y cuánto | `EA1/05`, `EA3/08` |

### Entrega final — Integración

Unir batch (histórico) y tiempo real en una sola arquitectura y un solo panel, con el informe completo y un
anexo de **evidencias** de los controles.

---

## 3. Estructura sugerida del informe

1. Portada e índice.
2. Resumen ejecutivo (media página: problema, solución, resultado).
3. Contexto y decisión que se quiere mejorar.
4. Justificación Big Data (5V con cifras).
5. Arquitectura (diagrama + tabla de herramientas y su equivalente en la nube).
6. Gobierno de datos y ciclo de vida.
7. Flujos de datos y orquestación.
8. Calidad y controles.
9. Resultados: panel y respuesta a la decisión.
10. Conclusiones y trabajo futuro.
11. Anexos: evidencias (tabla de control de ejecuciones, cuarentena, pruebas de re-ejecución, historial de tablas).

**Evidencia útil** para el anexo, que los notebooks del repo ya producen:

- Tabla `control_ejecuciones` con corridas OK, OMITIDA y ERROR (`EA2/08`).
- Resultado de las pruebas de re-ejecución (`assert` de idempotencia) (`EA2/08`, `EA3/08`).
- Conteo de rechazos por regla (`EA2/09`) y tabla de cuarentena (`EA1/05`, `EA2/08`).
- `DESCRIBE HISTORY` de las tablas Delta y el registro de linaje (`EA1/05`).

---

## 4. Lista de autoevaluación

Antes de cada entrega, revisa:

- [ ] La decisión de negocio está escrita en una frase y el panel la responde.
- [ ] Cada herramienta elegida tiene un motivo (y hay al menos una descartada con su motivo).
- [ ] Todas las tablas tienen dueño, clasificación y retención.
- [ ] Los datos personales están seudonimizados o justificados.
- [ ] El pipeline se puede ejecutar dos veces seguidas sin duplicar datos (y hay evidencia).
- [ ] Se puede reprocesar una fecha sin tocar las demás.
- [ ] Cada fila sabe qué ejecución la escribió.
- [ ] Las filas rechazadas quedan con su motivo.
- [ ] Las fuentes y sus licencias están citadas.
- [ ] El diagrama de arquitectura coincide con lo que realmente se construyó.
