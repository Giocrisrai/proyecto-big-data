# Datos del curso: origen y licencias

Todos los datos de esta carpeta son **públicos o sintéticos**. Antes de publicar el repositorio
o reutilizar un archivo fuera del curso, revisa la licencia de su origen (la columna "Estado"
indica qué se verificó).

| Archivo | Origen | Licencia declarada en el origen | Estado |
|---|---|---|---|
| `netflix_titles.csv` | Kaggle, *Netflix Movies and TV Shows* (Shivam Bansal), versión de sep-2021 — <https://www.kaggle.com/datasets/shivamb/netflix-shows> | CC0: dominio público | ✅ verificada en la ficha de Kaggle (dic-2026) |
| `cartas_magic.csv` | Kaggle, *MtG: Standard Legal Cards 2012-June 2021* (Earl Arredondo), archivo `historyOfSet.csv` (idéntico byte a byte) — <https://www.kaggle.com/datasets/earlarredondo/magic-the-gathering-standrd-cardsjul-2012present> | "Data files © Original Authors" (sin licencia abierta). Los nombres e imágenes de cartas son propiedad de Wizards of the Coast | ⚠️ uso educativo interno; **no redistribuir públicamente**. Alternativa abierta: datos masivos de Scryfall (<https://scryfall.com/docs/api/bulk-data>) |
| `ufo_sightings.xlsx` | Reportes del NUFORC (National UFO Reporting Center, <https://nuforc.org/>) en la versión tabular difundida en Kaggle como *UFO sightings around the world* (columnas `Date_time`, `UFO_shape`, `length_of_encounter_seconds`…) | No verificada: el texto de los reportes pertenece al NUFORC | ⚠️ uso educativo interno; confirmar origen exacto antes de publicar |
| `flights.csv` | Vuelos 2014 desde Portland y Seattle (PDX/SEA), datos del Bureau of Transportation Statistics de EE. UU. (como el paquete R `pnwflights14`) — <https://www.transtats.bts.gov/> | Datos del gobierno de EE. UU. (dominio público) | ℹ️ origen deducido por el esquema |
| `sales.csv`, `stores.csv` | Kaggle, competencia *Walmart Recruiting – Store Sales Forecasting* (`train.csv` y `stores.csv`; mismas 421 570 filas) — <https://www.kaggle.com/c/walmart-recruiting-store-sales-forecasting> | Reglas de la competencia (uso no comercial ligado a la competencia) | ⚠️ revisar antes de publicar; alternativa: generar ventas sintéticas con `scripts/generar_datos_streaming.py` |
| `streaming/*.jsonl` | Sintéticos, generados con `scripts/generar_datos_streaming.py` | Propios del repositorio | ✅ |

## Reglas para agregar datos

1. Solo datos **públicos con licencia que permita redistribución** o **sintéticos**.
2. Nada que provenga de material de evaluación institucional ni de otras asignaturas.
3. Archivos grandes (más de ~10 MB) se **descargan al ejecutar** el notebook y quedan fuera de git
   (ver `.gitignore`); en el repositorio solo va una muestra pequeña para trabajar sin red.
4. Documenta el archivo en esta tabla: origen, enlace, licencia y fecha de verificación.
