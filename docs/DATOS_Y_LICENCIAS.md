# Datos y licencias

Auditoria de los datos que incluye o descarga el curso. **Fecha de verificacion: 2026-12-04.**
Este repositorio es publico: todo archivo incluido se redistribuye, por eso solo se conservan datos
de licencia abierta, datos del gobierno de EE. UU. / NYC o datos sinteticos propios.

Criterios: **(a)** abierta y compatible; **(b)** utilizable solo si el alumno la descarga de la fuente
(no se redistribuye); **(c)** incompatible (reemplazo obligatorio). Hoy **no queda ningun dataset (b) ni (c)
dentro del repositorio**.

## Tabla resumen

| Dataset (archivo) | Origen (URL) | Licencia | Como se obtiene | Atribucion | Clase |
|---|---|---|---|---|---|
| `netflix_titles.csv` | Kaggle, *Netflix Movies and TV Shows*, Shivam Bansal (version sep-2021) <https://www.kaggle.com/datasets/shivamb/netflix-shows> | **CC0: Public Domain** (verificada en la ficha de Kaggle, 2026-12-04) | En el repo (3 MB) | No exigida; se cita por cortesia: Shivam Bansal, Kaggle | a |
| `flights.csv` | Vuelos 2014 desde PDX/SEA; datos del Bureau of Transportation Statistics de EE. UU. (la misma estructura que el paquete R `pnwflights14`) <https://www.transtats.bts.gov/> | Obra del gobierno federal de EE. UU.: dominio publico (17 U.S.C. 105). **No pude leer el texto de la politica de datos de BTS** (el sitio bloquea clientes automaticos) y el origen exacto del archivo se **dedujo por el esquema**, no esta documentado | En el repo (10 MB) | Fuente: U.S. DOT, Bureau of Transportation Statistics | a (origen deducido) |
| `api/usgs_sismos_muestra.json` | USGS Earthquake Hazards Program, feed GeoJSON <https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php> | Dominio publico: "USGS-authored or produced data and information are considered to be in the U.S. Public Domain" (<https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits>, verificada). Pide dar credito | En el repo (48 KB, muestra grabada; se edito para simular una revision, ver campo `nota`) | "Credit: U.S. Geological Survey, Department of the Interior/USGS" | a |
| `tlc/muestra_yellow_tripdata_2024-01.parquet`, `tlc/taxi_zone_lookup.csv` | NYC Taxi & Limousine Commission, *TLC Trip Record Data*, ene-2024 <https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page> | Datos abiertos de la ciudad de Nueva York: la Open Data Law exige publicarlos "sin restricciones de uso" (FAQ oficial <https://www.nyc.gov/opendata/get-started/FAQs>). La ficha en NYC Open Data no declara una licencia con nombre (campo `license` vacio). Los terminos de nyc.gov (<https://www.nyc.gov/home/terms-of-use.page>) se refieren al sitio web, no al dataset | Muestra de 5.000 viajes en el repo (119 KB); el mes completo (~50 MB) se **descarga** al ejecutar `EA2/09` y queda fuera de git | "Fuente: NYC Taxi & Limousine Commission (TLC)" | a |
| `streaming/*.jsonl` | Sinteticos, `scripts/generar_datos_streaming.py` | Propios del repositorio | En el repo | No aplica | a |
| `sales.csv`, `stores.csv` | **Sinteticos**, `scripts/generar_datos_batch.py` (semilla fija). Reemplazan a *Walmart Recruiting - Store Sales Forecasting* | Propios del repositorio | En el repo (13 MB); se regeneran con el script | No aplica | a (reemplazo) |
| `cartas_magic.csv` | **Sintetico**, `scripts/generar_datos_batch.py`. Reemplaza a *MtG: Standard Legal Cards 2012-June 2021* | Propios del repositorio | En el repo (0,8 MB) | No aplica | a (reemplazo) |
| `ufo_sightings.xlsx` | **Sintetico**, `scripts/generar_datos_batch.py`. Reemplaza a un dataset de reportes del NUFORC | Propios del repositorio | En el repo (2 MB) | No aplica | a (reemplazo) |

## Datasets reemplazados (retirados del arbol)

**Advertencia:** los archivos originales siguen en el historial de git (no se reescribio), y este repositorio se publica con su historia: quien clone el repo publico aun puede obtenerlos de commits anteriores. Para eliminarlos de verdad hay que reescribir el historial (`git filter-repo`) o publicar una copia sin historia. No vuelvas a incluirlos en el arbol.

| Original | Licencia real verificada | Clase | Por que se retiro |
|---|---|---|---|
| Cartas Magic (`cartas_magic.csv`, Kaggle *magic-the-gathering-standrd-cardsjul-2012present*, Earl Arredondo) | La ficha de Kaggle declara **"Data files © Original Authors"** (verificado hoy en la API publica de Kaggle). Sin licencia abierta; ademas los datos se rasparon de Scryfall y los nombres/imagenes de cartas son de Wizards of the Coast | c | No se puede redistribuir en un repo publico |
| Avistamientos UFO (`ufo_sightings.xlsx`, copia de Kaggle de reportes NUFORC) | **No verificada.** No pude abrir la ficha exacta de Kaggle (la API exige autenticacion) ni los terminos de nuforc.org (403). Una busqueda mostro que copias del mismo contenido en Hugging Face advierten que el NUFORC restringe la reproduccion de su base | c por precaucion (sin licencia verificable) | Sin licencia abierta comprobable; los textos de los reportes pertenecen al NUFORC |
| Ventas Walmart (`sales.csv`, `stores.csv`, competencia Kaggle *walmart-recruiting-store-sales-forecasting*) | **Texto de las reglas no verificado** (la pagina de reglas exige JavaScript y no pude leerla). Los datos de competencias de Kaggle se publican bajo las reglas de la competencia ("competition use"), no bajo licencia abierta | c por precaucion | Sin licencia abierta; las reglas de competencia no autorizan redistribuir |

### Como se conserva la leccion

Los reemplazos mantienen **nombres de archivo, esquema, tamano y trampas didacticas**:

- `sales.csv`: 421.570 filas, 45 tiendas, 81 departamentos, 143 semanas (viernes desde 05/02/2010), fechas `dd/MM/yyyy`, ~0,3 % de ventas negativas, ~7 % de semanas festivas. `stores.csv`: 45 tiendas, tipos A/B/C.
- `cartas_magic.csv`: 6.197 cartas de un juego **ficticio**; `cardCmc` sigue siendo texto (`{2} {G}`) con nulos en tierras, `creatureType`/`powTough` nulos fuera de criaturas, espacios finales en algunos `cardType`. Las imagenes apuntan a `ejemplo.invalid`.
- `ufo_sightings.xlsx`: 30.000 reportes **ficticios** (el original tenia ~80.000), mismas 11 columnas, nulos en fecha/pais/estado/forma y duraciones atipicas.

Los **valores numericos de los resultados cambian** respecto al dataset real (totales, promedios, rankings); los
notebooks no fijan esas cifras (las celdas de ejercicio estan para completar). Para regenerar:

```bash
uv run python scripts/generar_datos_batch.py --salida datos          # todo
uv run python scripts/generar_datos_batch.py --salida datos --solo ventas   # solo un grupo
```

## Pendientes

Ninguno bloqueante. Mejora opcional: si se quiere volver a trabajar con ventas reales, usar un dataset con
licencia abierta explicita (por ejemplo, ventas minoristas publicadas como CC0 / CC-BY) tras verificar su ficha;
no se hizo porque el sintetico encaja sin tocar los notebooks.

## Reglas para agregar datos

Ver `datos/README.md`.
