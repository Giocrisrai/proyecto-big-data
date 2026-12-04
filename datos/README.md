# Datos del curso: origen y licencias

Todos los datos de esta carpeta son **públicos con licencia verificada o sintéticos**. Antes de publicar el repositorio
o reutilizar un archivo fuera del curso, revisa la licencia de su origen (la columna "Estado"
indica qué se verificó).

| Archivo | Origen | Licencia | Estado |
|---|---|---|---|
| `netflix_titles.csv` | Kaggle, *Netflix Movies and TV Shows* (Shivam Bansal), sep-2021 | CC0: dominio publico | verificada (2026-12-04) |
| `flights.csv` | Vuelos 2014 PDX/SEA, datos del BTS de EE. UU. (origen deducido por el esquema) | Obra del gobierno federal de EE. UU. (dominio publico) | texto de la politica de BTS no verificado |
| `sales.csv`, `stores.csv` | **Sinteticos** (`scripts/generar_datos_batch.py`) | Propios del repositorio | reemplazan al dataset Walmart de Kaggle |
| `cartas_magic.csv` | **Sintetico** (`scripts/generar_datos_batch.py`), juego ficticio | Propio del repositorio | reemplaza al dataset de Kaggle (c) Original Authors |
| `ufo_sightings.xlsx` | **Sintetico** (`scripts/generar_datos_batch.py`) | Propio del repositorio | reemplaza a reportes NUFORC sin licencia verificable |
| `streaming/*.jsonl` | Sinteticos (`scripts/generar_datos_streaming.py`) | Propios del repositorio | ok |
| `api/usgs_sismos_muestra.json` | USGS, feed publico de sismos | Dominio publico (EE. UU.); creditar al USGS | verificada |
| `tlc/*` | NYC TLC, ene-2024 (muestra) | Open Data de NYC, sin restricciones de uso | verificada (sin licencia con nombre) |

Detalle, URLs, atribuciones y datasets retirados: [`docs/DATOS_Y_LICENCIAS.md`](../docs/DATOS_Y_LICENCIAS.md).

## Reglas para agregar datos

1. Solo datos **públicos con licencia que permita redistribución** o **sintéticos**.
2. Nada que provenga de material de evaluación institucional ni de otras asignaturas.
3. Archivos grandes (más de ~10 MB) se **descargan al ejecutar** el notebook y quedan fuera de git
   (ver `.gitignore`); en el repositorio solo va una muestra pequeña para trabajar sin red.
4. Documenta el archivo en esta tabla: origen, enlace, licencia y fecha de verificación.
