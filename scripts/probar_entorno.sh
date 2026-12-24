#!/usr/bin/env bash
# Prueba el perfil completo ya levantado, servicio por servicio y de punta a punta:
# transacciones -> Kafka -> Spark -> Postgres -> Grafana. No borra datos.
# Uso: docker compose --profile completo up -d && ./scripts/probar_entorno.sh
set -uo pipefail
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1   # Git Bash (Windows): no traducir las rutas del contenedor

puerto() { docker compose --profile completo port "$1" "$2" | sed 's/.*://'; }
fallas=0
# prueba "nombre" segundos_maximos comando...: repite hasta que funcione o se acabe el tiempo
prueba() {
  local nombre="$1" limite=$((SECONDS + $2)) salida; shift 2
  until salida=$("$@" 2>&1); do
    if [ $SECONDS -ge $limite ]; then
      echo "[FALLA] $nombre"; echo "$salida" | tail -n 15 | sed 's/^/        /'; fallas=$((fallas + 1)); return
    fi
    sleep 5
  done
  echo "[OK]    $nombre"
}

# contiene patrón comando...: muestra la salida y comprueba que incluya el patrón
contiene() {
  local patron="$1" texto; shift
  texto=$("$@" 2>&1); echo "$texto"
  grep -qE -- "$patron" <<<"$texto"
}

verificacion_curso() { contiene 'Entorno completo OK' docker exec bigdata-jupyter python scripts/verificar_entorno.py; }
kafka_topics() { docker exec bigdata-kafka /opt/kafka/bin/kafka-topics.sh --list --bootstrap-server localhost:29092; }
hive_sql() {
  contiene '^prueba_entorno$' docker exec bigdata-hive-server /opt/hive/bin/beeline -u jdbc:hive2://localhost:10000/ \
    --silent=true --outputformat=csv2 -e 'CREATE TABLE IF NOT EXISTS prueba_entorno (n INT); SHOW TABLES;'
}
prometheus_objetivos() {
  contiene '"3"\]' curl -fsS "http://localhost:$(puerto prometheus 9090)/api/v1/query?query=count(up==1)"
}
lotes() { docker exec bigdata-postgres psql -U "${POSTGRES_USER:-hive}" -d analytics -tAc 'SELECT count(*) FROM ventas_agg' | tr -d '[:space:]'; }
llegan_lotes() { local n; n=$(lotes); echo "lotes: antes $antes, ahora ${n:-sin respuesta}"; [ "${n:-0}" -gt "$antes" ]; }
grafana_lee_ventas() {
  contiene '"values":\[\[[1-9]' curl -fsS -H 'Content-Type: application/json' "http://localhost:$(puerto grafana 3000)/api/ds/query" -d '{"from":"now-1h","to":"now",
    "queries":[{"refId":"A","datasource":{"uid":"postgres_analytics"},"format":"table","rawSql":"SELECT count(*) AS lotes FROM ventas_agg"}]}'
}

prueba "Verificación del curso (11/11)" 300 verificacion_curso
prueba "Kafka lista sus topics" 60 kafka_topics
prueba "Hive crea y lista una tabla por SQL" 240 hive_sql
prueba "Prometheus recibe métricas de sus 3 fuentes" 120 prometheus_objetivos

antes=$(lotes); antes=${antes:-0}
prueba "Se inicia el dashboard en vivo" 5 ./scripts/iniciar_dashboard_vivo.sh 300 5
prueba "Las ventas llegan de Kafka a Postgres con Spark" 180 llegan_lotes
prueba "Grafana lee las ventas" 30 grafana_lee_ventas
./scripts/detener_dashboard_vivo.sh >/dev/null

if [ $fallas -gt 0 ]; then echo "$fallas prueba(s) fallaron"; exit 1; fi
echo "Entorno completo: todo funciona"
