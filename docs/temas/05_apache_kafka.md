# 05 · Apache Kafka

## Qué es

Un **registro de eventos distribuido**: los productores escriben mensajes en *topics*, Kafka los
guarda en orden y por un tiempo configurable, y los consumidores los leen a su ritmo. Desacopla
a quien genera los datos de quien los procesa.

## Conceptos

| Concepto | Qué es |
|---|---|
| **Topic** | Categoría de mensajes (`transacciones`, `sismos`) |
| **Partición** | Subdivisión ordenada de un topic; la unidad de paralelismo |
| **Offset** | Posición de un mensaje dentro de su partición |
| **Clave** | Determina la partición: mismos eventos de una clave quedan en orden |
| **Grupo de consumidores** | Reparte las particiones entre varios consumidores |
| **Retención** | Cuánto tiempo (o espacio) se guardan los mensajes |

## KRaft

Desde Kafka 4.0 los metadatos del clúster los gestiona el propio Kafka (**KRaft**); ZooKeeper
ya no existe. El compose del curso levanta un solo nodo que es *broker* y *controller* a la vez.

## Garantías y duplicados

Por defecto Kafka entrega **al menos una vez**: ante un reintento, un mensaje puede llegar
dos veces. Por eso los procesos que consumen deben ser **idempotentes** o eliminar duplicados
con una clave del evento (ver `EA3/08`).

## Ingesta desde APIs

- **REST (polling)**: se consulta un endpoint cada cierto tiempo; simple, pero las ventanas se
  solapan y aparecen duplicados.
- **WebSocket / push**: el servidor envía eventos en cuanto ocurren; menor latencia, conexión
  abierta que hay que mantener y reconectar.
- En ambos casos, un pequeño **productor** normaliza el evento y lo publica en Kafka.

## Equivalentes gestionados

Google Pub/Sub, Amazon Kinesis / MSK, Azure Event Hubs.

## Para leer más

- Documentación de Kafka: <https://kafka.apache.org/documentation/>
- Introducción: <https://kafka.apache.org/intro>
- Cliente `kafka-python`: <https://kafka-python.readthedocs.io/>
- Pub/Sub, conceptos: <https://cloud.google.com/pubsub/docs/overview>
