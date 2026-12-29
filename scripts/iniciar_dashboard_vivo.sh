#!/usr/bin/env bash
# Inicia el pipeline completo para alimentar el dashboard de Grafana en vivo.
# Uso: ./scripts/iniciar_dashboard_vivo.sh [duracion_seg] [velocidad_tx_s]
set -euo pipefail
export MSYS_NO_PATHCONV=1   # Git Bash (Windows): no traducir las rutas del contenedor

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR"

DURACION="${1:-3600}"   # segundos del generador (default: 1 hora)
VELOCIDAD="${2:-5}"     # transacciones por segundo

echo "============================================================"
echo "  Pipeline Grafana en vivo"
echo "  Generador: ${VELOCIDAD} tx/s durante ${DURACION}s"
echo "============================================================"

# 1. Verificar que el stack completo está arriba
if ! docker ps --format '{{.Names}}' | grep -q '^bigdata-jupyter$'; then
  echo "ERROR: bigdata-jupyter no está corriendo."
  echo "Levanta el stack: docker compose --profile completo up -d"
  exit 1
fi

# 2. Crear base analytics y tabla si no existen (entornos ya instalados)
if ! docker exec bigdata-postgres psql -U hive -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='analytics';" | grep -q 1; then
  echo ">> Creando base 'analytics' y tabla ventas_agg..."
  docker exec -i bigdata-postgres psql -U hive -d postgres < docker/postgres/initdb/01_analytics.sql
else
  echo ">> Base 'analytics' OK"
  docker exec bigdata-postgres psql -U hive -d analytics -c \
    "CREATE TABLE IF NOT EXISTS ventas_agg (region TEXT, n_tx BIGINT, monto_total BIGINT, actualizado_en TIMESTAMP DEFAULT now());" >/dev/null
fi

# 3. Detener procesos previos del pipeline (si existen)
echo ">> Deteniendo procesos previos del pipeline..."
docker exec bigdata-jupyter pkill -f 'streaming_a_postgres.py' 2>/dev/null || true
docker exec bigdata-jupyter pkill -f 'generar_datos_streaming.py' 2>/dev/null || true
sleep 2

# 4. Crear el topic antes que Spark: si no existe al conectarse, el job termina con error
echo ">> Asegurando el topic 'transacciones'..."
docker exec bigdata-kafka /opt/kafka/bin/kafka-topics.sh --create --if-not-exists \
  --topic transacciones --bootstrap-server localhost:29092 >/dev/null

# 5. Lanzar job Spark Streaming (background; registro en /tmp/streaming.log del contenedor)
echo ">> Iniciando Spark Streaming (Kafka -> Postgres)..."
docker exec -d bigdata-jupyter sh -c 'exec python /home/jovyan/scripts/streaming_a_postgres.py >/tmp/streaming.log 2>&1'

# 6. Esperar a que Spark arranque
echo ">> Esperando que Spark inicie (~30s)..."
sleep 30

# 7. Lanzar generador de transacciones (background dentro del contenedor)
echo ">> Iniciando generador de transacciones (${VELOCIDAD} tx/s, ${DURACION}s)..."
docker exec -d bigdata-jupyter python /home/jovyan/scripts/generar_datos_streaming.py \
  --tipo transacciones --velocidad "${VELOCIDAD}" --duracion "${DURACION}" --topic transacciones

# 8. Mostrar URLs
GRAFANA_PORT="${GRAFANA_PORT:-3000}"
if [ -f .env ]; then
  GRAFANA_PORT=$(grep -E '^GRAFANA_PORT=' .env 2>/dev/null | cut -d= -f2 || echo "${GRAFANA_PORT}")
fi

echo ""
echo "============================================================"
echo "  Pipeline iniciado. Abre Grafana:"
echo "  http://localhost:${GRAFANA_PORT}/d/bigdata-negocio"
echo ""
echo "  Dashboards disponibles:"
echo "    Negocio:  http://localhost:${GRAFANA_PORT}/d/bigdata-negocio"
echo "    Infra:    http://localhost:${GRAFANA_PORT}/d/bigdata-infra"
echo ""
echo "  Para detener:"
echo "    ./scripts/detener_dashboard_vivo.sh"
echo "============================================================"
