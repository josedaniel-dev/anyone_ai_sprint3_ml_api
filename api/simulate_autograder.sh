#!/usr/bin/env bash
set -euo pipefail

# =====================================================
# 🧪 Simulación de pruebas ocultas del autograder (v4.1 corregida)
# =====================================================

GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m"
LOG_FILE="autograder_debug.log"
SERVER_LOG="uvicorn_startup.log"

VERBOSE=false
CLEAN=false

for arg in "$@"; do
  case $arg in
    -v|--verbose|--debug) VERBOSE=true ;;
    -c|--clean) CLEAN=true ;;
  esac
done

# -----------------------------------------------------
# 🧹 Limpieza opcional
# -----------------------------------------------------
if $CLEAN; then
  echo -e "${YELLOW}🧹 Limpiando cachés y logs...${NC}"
  find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
  find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
  rm -f local_test.db tests/dog.jpeg "$LOG_FILE" "$SERVER_LOG"
  echo -e "${GREEN}✅ Limpieza completa.${NC}"
fi

exec &> >(tee -a "$LOG_FILE")
echo -e "${GREEN}🧪 Iniciando simulación autograder...${NC}"

if $VERBOSE; then
  set -x
  echo -e "${YELLOW}🧩 DEBUG MODE ACTIVADO${NC}"
fi

# -----------------------------------------------------
# 🐍 Activar entorno virtual
# -----------------------------------------------------
echo -e "${GREEN}🐍 Verificando entorno virtual...${NC}"
if [ -d "venv" ]; then
  source venv/bin/activate
  echo -e "${GREEN}✅ Entorno virtual activado.${NC}"
else
  echo -e "${RED}❌ No se encontró venv.${NC}"
  exit 1
fi

# -----------------------------------------------------
# 🧹 Limpieza previa
# -----------------------------------------------------
echo -e "${YELLOW}🧹 Cerrando procesos antiguos...${NC}"
fuser -k 8000/tcp >/dev/null 2>&1 || true
pkill -f uvicorn >/dev/null 2>&1 || true
pkill -f python >/dev/null 2>&1 || true
sleep 1

trap 'echo -e "${YELLOW}🧹 Limpiando servidor...${NC}"; if [ -n "${SERVER_PID:-}" ]; then kill "$SERVER_PID" >/dev/null 2>&1 || true; fi' EXIT

# -----------------------------------------------------
# 💽 Modo de base de datos
# -----------------------------------------------------
if grep -q "sqlite" app/db.py 2>/dev/null; then
  echo -e "${YELLOW}💽 Modo local detectado → SQLite.${NC}"
else
  echo -e "${GREEN}🐘 Modo Docker/Postgres.${NC}"
fi

# -----------------------------------------------------
# 🔍 Autodetección del módulo principal
# -----------------------------------------------------
if   [ -f "main.py" ];         then MODULE="main:app"
elif [ -f "app/main.py" ];     then MODULE="app.main:app"
elif [ -f "api/app/main.py" ]; then MODULE="api.app.main:app"
else
  echo -e "${RED}❌ No se encontró ningún main.py válido.${NC}"
  ls -R | head -40
  exit 1
fi
echo -e "${YELLOW}📦 Módulo detectado: ${MODULE}${NC}"

# -----------------------------------------------------
# 🧪 Validar import real (sin split)
# -----------------------------------------------------
echo -e "${YELLOW}🔎 Verificando import del módulo...${NC}"
MODULE_NAME="${MODULE%%:*}"  # parte antes de los dos puntos
if ! ./venv/bin/python3 - <<PYCODE
import importlib, traceback, sys
try:
    importlib.import_module("${MODULE_NAME}")
    print("IMPORT_OK")
except Exception:
    print("IMPORT_FAIL")
    traceback.print_exc()
    sys.exit(2)
PYCODE
then
  echo -e "${RED}❌ Error al importar módulo '${MODULE_NAME}'.${NC}"
  exit 1
fi

# -----------------------------------------------------
# 🚀 Iniciar servidor
# -----------------------------------------------------
echo -e "${YELLOW}🚀 Iniciando servidor uvicorn...${NC}"
: > "$SERVER_LOG"
./venv/bin/uvicorn "$MODULE" --host 127.0.0.1 --port 8000 --log-level info >"$SERVER_LOG" 2>&1 &
SERVER_PID=$!

echo -e "${YELLOW}⏳ Esperando que el servidor levante (20s máx)...${NC}"
for i in {1..20}; do
  if curl -s http://127.0.0.1:8000/docs >/dev/null; then
    echo -e "${GREEN}✅ Servidor disponible en ${i}s.${NC}"
    break
  fi
  if ! ps -p "$SERVER_PID" >/dev/null; then
    echo -e "${RED}❌ Uvicorn murió durante arranque.${NC}"
    tail -n 40 "$SERVER_LOG" || true
    exit 1
  fi
  sleep 1
  [[ $i -eq 20 ]] && {
    echo -e "${RED}❌ Timeout: no respondió.${NC}"
    tail -n 40 "$SERVER_LOG" || true
    exit 1;
  }
done

BASE_URL="http://127.0.0.1:8000"
IMG_PATH="tests/dog.jpeg"
mkdir -p tests
[[ ! -f "$IMG_PATH" ]] && echo "fakeimage" > "$IMG_PATH"

# =====================================================
# 🔹 TESTS
# =====================================================
echo -e "${YELLOW}1️⃣ Probando /login ...${NC}"
LOGIN_RESP=$(curl -s -X POST "$BASE_URL/login" -F "username=admin@example.com" -F "password=admin")
TOKEN=$(echo "$LOGIN_RESP" | grep -o '"dummy_token"' || true)
if [[ "$TOKEN" ]]; then
  echo -e "${GREEN}✅ /login OK.${NC}"
else
  echo -e "${RED}❌ /login FAIL → $LOGIN_RESP${NC}"
fi

echo -e "${YELLOW}2️⃣ Probando /model/predict ...${NC}"
PREDICT_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/model/predict" -F "file=@$IMG_PATH")
if [[ "$PREDICT_CODE" == "200" ]]; then
  echo -e "${GREEN}✅ /model/predict OK.${NC}"
else
  echo -e "${RED}❌ /model/predict FAIL → código: $PREDICT_CODE${NC}"
fi

echo -e "${YELLOW}3️⃣ Probando /feedback ...${NC}"
FEEDBACK_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/feedback" -F "feedback_text=Great model!")
if [[ "$FEEDBACK_CODE" == "200" ]]; then
  echo -e "${GREEN}✅ /feedback OK.${NC}"
else
  echo -e "${RED}❌ /feedback FAIL → código: $FEEDBACK_CODE${NC}"
fi

echo -e "\n${GREEN}🧭 Simulación completada.${NC}"
