#!/usr/bin/env bash
set -euo pipefail

GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m"
LOG_FILE="autograder_debug.log"
UVILOG="uvicorn_startup.log"

echo -e "${YELLOW}🩺 Iniciando diagnóstico extendido del autograder...${NC}"

# 1️⃣ Ejecutar simulación
bash simulate_autograder.sh --clean --verbose || true

# 2️⃣ Verificar logs principales
if [ -f "$LOG_FILE" ]; then
  echo -e "${YELLOW}🧾 Resumen de resultados:${NC}"
  grep -E "✅|❌" "$LOG_FILE" | sed 's/^/   /'
else
  echo -e "${RED}⚠️ No se encontró archivo de log principal (${LOG_FILE}).${NC}"
fi

# 3️⃣ Probar endpoints manualmente
echo -e "${YELLOW}🔎 Verificando endpoints activos...${NC}"
declare -A endpoints=(
  ["openapi.json"]="GET"
  ["login"]="POST"
  ["model/predict"]="POST"
  ["feedback"]="POST"
)

for ep in "${!endpoints[@]}"; do
  if [[ "${endpoints[$ep]}" == "POST" && "$ep" == "login" ]]; then
    code=$(curl -s -o /dev/null -w "%{http_code}" -F "username=admin@example.com" -F "password=admin" http://127.0.0.1:8000/$ep)
  elif [[ "${endpoints[$ep]}" == "POST" && "$ep" == "model/predict" ]]; then
    code=$(curl -s -o /dev/null -w "%{http_code}" -F "file=@tests/dog.jpeg" http://127.0.0.1:8000/$ep)
  elif [[ "${endpoints[$ep]}" == "POST" && "$ep" == "feedback" ]]; then
    code=$(curl -s -o /dev/null -w "%{http_code}" -F "feedback_text=ok" http://127.0.0.1:8000/$ep)
  else
    code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/$ep)
  fi

  if [[ "$code" == "200" || "$code" == "201" ]]; then
    echo -e "   ${GREEN}✅ $ep → $code${NC}"
  else
    echo -e "   ${RED}❌ $ep → $code${NC}"
  fi
done

# 4️⃣ Si hay error, mostrar últimas líneas de logs
if grep -q "❌" "$LOG_FILE"; then
  echo -e "${RED}⚠️ Se detectaron errores. Últimas líneas de ${UVILOG}:${NC}"
  tail -n 20 "$UVILOG" 2>/dev/null || echo "No hay logs disponibles."
else
  echo -e "${GREEN}✨ Todo parece funcionar correctamente.${NC}"
fi

echo -e "${GREEN}🧭 Diagnóstico finalizado.${NC}"
