# Tareas — Flask + PostgreSQL con CI/CD a asir2devops.com

App CRUD de tareas (interfaz web + API REST) desplegada automáticamente con GitHub Actions.

## Pipeline (`.github/workflows/ci-cd.yml`)
1. **test** — `ruff` + `pytest` contra un PostgreSQL real (service container)
2. **build** — imagen Docker → `ghcr.io/<usuario>/<repo>` (`latest` + `sha-xxxx`); en PRs solo construye
3. **deploy** — SSH al VPS, `docker compose pull && up -d`, smoke test a `/health`

## Endpoints
| Método | Ruta | Acción |
|---|---|---|
| GET | `/` | Listado (web) |
| GET/POST | `/tareas/nueva` | Crear (web) |
| GET/POST | `/tareas/<id>/editar` | Editar (web) |
| POST | `/tareas/<id>/borrar` | Borrar (web) |
| GET | `/api/tareas` | Listar (JSON) |
| POST | `/api/tareas` | Crear |
| GET | `/api/tareas/<id>` | Obtener |
| PUT | `/api/tareas/<id>` | Actualizar |
| DELETE | `/api/tareas/<id>` | Borrar |
| GET | `/health` | Estado app + BD |
| GET | `/api/` | Índice de la API con estadísticas |

La API también se publica en **https://api.asir2devops.com** (sin el prefijo `/api`): `/`, `/tareas`, `/tareas/<id>`, `/tareas?completada=true`.

## Ejecutar en local
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pytest -v
flask --app app init-db && flask --app app run --debug
```

## Secrets del repositorio
`VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY` (opcional `VPS_PORT`).

## VPS
Copiar `vps/docker-compose.yml`, `vps/Caddyfile` y `vps/.env.example` (como `.env`) en `~/stacks/ghcicd`.
