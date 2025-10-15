# Forzar bash en vez de /bin/sh
SHELL=/bin/bash
.ONESHELL:
.SHELLFLAGS=-eu -o pipefail -c

# --- Infra básica ---
up:
	docker-compose up -d

down:
	docker-compose down -v --remove-orphans

rebuild:
	docker-compose build --no-cache

# --- Servicios específicos ---
rebuild-api:
	docker-compose build api

rebuild-model:
	docker-compose build model

logs:
	docker-compose logs -f

# --- DB & Seed ---
seed:
	docker exec ml_api python3 /src/app/seed.py

db-shell:
	docker exec -it postgres_db psql -U postgres -d sp3

# --- Test generales ---
test:
	pytest tests/

test-api:
	docker-compose run --rm api pytest -v --maxfail=1 --disable-warnings

test-model:
	docker-compose run --rm --entrypoint "" model pytest -v --maxfail=1 --disable-warnings

# --- Test rápidos ---
test-model-fast:
	docker-compose run --rm --entrypoint "" model pytest -v -m "not slow" --maxfail=1 --disable-warnings

# --- Test específicos ---
test-api-all:
	docker-compose run --rm api pytest -v --maxfail=1 --disable-warnings

test-api-model:
	docker-compose run --rm api pytest -v tests/test_router_model.py --maxfail=1 --disable-warnings

test-api-auth:
	docker-compose run --rm api pytest -v tests/test_router_auth.py --maxfail=1 --disable-warnings

# --- Estilo / formato ---
format:
	black .
	isort . --profile black

# --- Limpieza ---
clean:
	docker system prune -af --volumes

# --- Shots ---
.PHONY: shot shot-express prepare shot-all

prepare:
	@chmod +x shots/*.sh || true
	@sed -i 's/\r$$//' shots/*.sh Makefile || true   # quita CRLF por si quedaron finales de línea de Windows

shot: prepare
	./shots/shot-definitivo.sh

shot-express: prepare
	./shots/shot-express.sh

shot-seed-test:
	./shots/shot-seed-test.sh

# --- Flujo completo en un solo comando ---
shot-all: down rebuild up seed test-api test-model
	@echo "✅ Flujo completo terminado sin errores"
