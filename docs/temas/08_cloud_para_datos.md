# 08 · Cloud computing para datos

## Modelos de servicio

- **IaaS**: arriendas máquinas virtuales y administras todo lo demás (Compute Engine, EC2).
- **PaaS / gestionado**: el proveedor opera el software (Dataproc administra el clúster Spark).
- **Serverless**: no ves máquinas; pagas por uso (BigQuery, Dataflow, Pub/Sub).

Cuanto más gestionado, menos operación y menos control. La elección depende del equipo,
del costo y de cuán estándar sea el problema.

## Equivalencias de este repositorio

| Necesidad | En el repo (local, abierto) | Google Cloud | AWS | Azure |
|---|---|---|---|---|
| Almacenar archivos | Carpetas/volúmenes Docker | Cloud Storage | S3 | Blob Storage / ADLS |
| Procesar con Spark | Spark `local[*]` en Jupyter | Dataproc | EMR / Glue | HDInsight / Synapse / Fabric |
| Mensajería de eventos | Kafka (KRaft) | Pub/Sub | Kinesis / MSK | Event Hubs |
| Procesar streams | Spark Structured Streaming | Dataflow | Managed Flink | Stream Analytics |
| Data warehouse SQL | Spark SQL, DuckDB, Delta | BigQuery | Redshift / Athena | Synapse / Fabric |
| Catálogo | Hive Metastore | Dataplex / BigLake | Glue Data Catalog | Purview |
| Dashboard | Plotly, ipywidgets, Grafana | Looker Studio | QuickSight | Power BI |
| Observabilidad | Prometheus + Grafana | Cloud Monitoring | CloudWatch | Azure Monitor |

## Criterios para elegir

1. ¿Qué V del problema es crítica? (tema 01)
2. ¿Batch, streaming o ambos?
3. ¿Quién opera la plataforma y con qué presupuesto?
4. ¿Dónde están hoy los datos y quién debe acceder a ellos (gobierno, tema 09)?
5. ¿Qué tan fácil es salir del proveedor (formatos abiertos vs propietarios)?

## Para leer más

- Google Cloud, productos de analítica: <https://cloud.google.com/solutions/smart-analytics>
- Dataproc: <https://cloud.google.com/dataproc/docs>
- BigQuery: <https://cloud.google.com/bigquery/docs>
- Pub/Sub: <https://cloud.google.com/pubsub/docs>
- Dataflow: <https://cloud.google.com/dataflow/docs>
- Looker Studio: <https://cloud.google.com/looker-studio>
- Google Cloud Skills Boost (labs prácticos): <https://www.cloudskillsboost.google/>
