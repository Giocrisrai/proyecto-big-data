# 09 · Gobierno de datos y ciclo de vida del dato

## Qué es gobernar datos

Definir **quién** puede hacer **qué** con **cuáles** datos, **con qué calidad** y **por cuánto
tiempo**, y poder demostrarlo. No es solo una política escrita: tiene que verse en la plataforma.

## Prácticas y cómo se ven en el repositorio

| Práctica | Pregunta | Herramienta en el curso |
|---|---|---|
| **Catálogo** | ¿Qué tablas existen, qué significa cada columna, quién es el dueño? | Comentarios y propiedades de tabla (`COMMENT`, `TBLPROPERTIES`), metastore |
| **Linaje** | ¿De dónde viene este dato y qué proceso lo produjo? | `DESCRIBE HISTORY`, columnas de auditoría (`_fuente`, `_id_ejecucion`) |
| **Calidad** | ¿Cumple las reglas? | Restricciones `CHECK` / `NOT NULL` de Delta, reglas de validación con cuarentena |
| **Seguridad y privacidad** | ¿Se exponen datos personales? | Seudonimización con hash, enmascaramiento, vistas restringidas |
| **Auditoría** | ¿Quién cambió qué y cuándo? | Historial de la tabla, tabla de control de ejecuciones |
| **Retención** | ¿Cuánto se guarda y cuándo se borra? | `DELETE` por antigüedad + `VACUUM`, `delta.deletedFileRetentionDuration` |
| **Versionado** | ¿Puedo reproducir un reporte de hace un mes? | *Time travel* (`VERSION AS OF`), `RESTORE` |

## Ciclo de vida del dato

1. **Creación / captura** — sistema de origen, API, sensor.
2. **Ingesta y almacenamiento** — capa bronze, sin modificar.
3. **Procesamiento** — limpieza, validación, enriquecimiento (silver).
4. **Uso** — modelos, dashboards, reportes (gold).
5. **Archivo** — datos que ya casi no se consultan pasan a almacenamiento barato.
6. **Eliminación** — se borran cuando vence su plazo o lo pide el titular.

En la nube estas etapas se apoyan en clases de almacenamiento y reglas de ciclo de vida
(Cloud Storage *lifecycle*), y en catálogos con políticas (Dataplex, Purview, Lake Formation).

## Marco legal en Chile

La Ley 21.719 (publicada el 13 de diciembre de 2024, vigente desde el 1 de diciembre de 2026)
modifica la Ley 19.628 y crea la Agencia de Protección de Datos Personales. Establece principios
como finalidad, proporcionalidad y seguridad, y derechos del titular como acceso, rectificación,
supresión y oposición. Un proyecto con datos personales debe poder mostrar **para qué** los usa,
**cuánto tiempo** los guarda y **cómo** los protege. Texto: <https://www.bcn.cl/leychile/navegar?idLey=21719>

## Para leer más

- Delta, restricciones: <https://docs.delta.io/latest/delta-constraints.html>
- Delta, historial, *time travel* y `VACUUM`: <https://docs.delta.io/latest/delta-utility.html>
- Cloud Storage, ciclo de vida de objetos: <https://cloud.google.com/storage/docs/lifecycle>
- Dataplex (gobierno en Google Cloud): <https://cloud.google.com/dataplex/docs>
- OpenLineage (estándar abierto de linaje): <https://openlineage.io/docs/>
