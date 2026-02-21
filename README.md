# Proyecto Final - Picas y Fijas (Cliente/Servidor)

Aplicación web cliente-servidor para jugar Picas y Fijas en modo solo (10 intentos) o PvP por sala (turnos).

## Requisitos
- Python 3.11+
- Pip

## Instalación
```bash
pip install -r requirements.txt
playwright install --with-deps chromium
```

## Ejecutar aplicación
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Abrir: `http://localhost:8000`

## Pruebas unitarias + BDD + Coverage
```bash
pytest
```

Incluye:
- Pruebas unitarias de lógica (`tests/test_game_logic.py`)
- Pruebas BDD de servicios (`tests/test_service_bdd.py`)
- Coverage mínimo de 85% (`pytest.ini`)

## Pruebas E2E
Con la app levantada en `http://127.0.0.1:8000`:
```bash
pytest e2e --no-cov
```

## Análisis estático
```bash
ruff check .
pylint app --fail-under=8.5
```

## CI
Workflow en `.github/workflows/ci.yml`:
- Ejecuta análisis estático
- Exige calificación mínima de `pylint` (8.5)
- Ejecuta tests con coverage mínimo (85%)
- Ejecuta pruebas E2E

## Persistencia en BD
El servidor guarda en BD:
- `game`: partidas (modo, jugadores, secretos, estado, ganador)
- `guess`: intentos (jugador, intento, picas y fijas)

Por defecto usa SQLite local (`games.db`) y puede usarse PostgreSQL con `DATABASE_URL`.
