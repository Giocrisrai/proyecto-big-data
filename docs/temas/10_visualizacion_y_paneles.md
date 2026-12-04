# 10 · Visualización y paneles de control

## Del gráfico a la decisión

Un panel de control existe para **decidir algo**. Antes de elegir gráficos, escribe:

1. ¿Quién lo mira y cada cuánto?
2. ¿Qué decisión toma con él?
3. ¿Qué indicador le avisa que debe actuar?

## Elegir el gráfico

| Quiero mostrar | Gráfico |
|---|---|
| Un número clave y su variación | Indicador (KPI) con comparación |
| Evolución en el tiempo | Líneas |
| Comparar categorías | Barras (ordenadas) |
| Distribución | Histograma o caja |
| Relación entre dos variables | Dispersión |
| Patrón en dos dimensiones (hora × día) | Mapa de calor |

Evita gráficos de torta con muchas categorías, ejes truncados sin aviso y colores sin significado.

## Un panel de 4 gráficos

Una estructura que funciona para casi cualquier caso batch:

1. **KPI** principal (total, promedio, variación).
2. **Tendencia** temporal.
3. **Ranking** de categorías.
4. **Distribución o patrón** (por hora, por segmento).

`EA2/09_modelo_estrella_y_dashboard` construye uno así con Plotly y explica cómo llevarlo a Looker Studio.

## Batch y tiempo real

- Batch: el panel se actualiza con cada carga (diaria, horaria).
- Tiempo real: se actualiza en segundos; importa la **frescura** del dato y mostrarla (Grafana en `EA3/07`).

## Para leer más

- *Guía de visualización de datos*, Generalitat de Cataluña (2019), licencia CC BY 4.0:
  copia en [`docs/guias/guia_visualizacion.pdf`](../guias/guia_visualizacion.pdf)
- Plotly para Python: <https://plotly.com/python/>
- Looker Studio, ayuda: <https://support.google.com/looker-studio>
- Grafana, paneles: <https://grafana.com/docs/grafana/latest/panels-visualizations/>
