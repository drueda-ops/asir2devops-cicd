# Entrega — CI/CD con GitHub Actions

[![CI/CD](https://github.com/drueda-ops/asir2devops-cicd/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/drueda-ops/asir2devops-cicd/actions/workflows/ci-cd.yml)

Aplicación Flask con CRUD de tareas sobre PostgreSQL, construida como imagen Docker, publicada en GitHub Container Registry y desplegada automáticamente en un VPS (sauron) detrás de Caddy con HTTPS automático.

| Servicio | URL |
|---|---|
| Web | https://asir2devops.com |
| API | https://api.asir2devops.com |
| Health check | https://asir2devops.com/health |

---

## 1. URL del repositorio

https://github.com/drueda-ops/asir2devops-cicd

## 2. Última ejecución en verde del workflow

<!-- RELLENAR: Actions → abre la última ejecución en verde → copia la URL del navegador -->
https://github.com/drueda-ops/asir2devops-cicd/actions/runs/XXXXXXXXXX

Historial de ejecuciones del workflow: https://github.com/drueda-ops/asir2devops-cicd/actions/workflows/ci-cd.yml

![Ejecución en verde](docs/capturas/01-workflow-verde.png)

El workflow `.github/workflows/ci-cd.yml` tiene tres jobs encadenados:

| Job | Qué hace | Cuándo se ejecuta |
|---|---|---|
| `test` | Lint con `ruff` y tests con `pytest` contra un PostgreSQL real (service container) | Push y pull request a `main` |
| `build` | Construye la imagen Docker y la publica en GHCR (`latest` + `sha-xxxxxxx`) | Solo si `test` pasa; en PR construye pero no publica |
| `deploy` | Por SSH: `docker compose pull` + `up -d` en el VPS y smoke test de la web y la API | Solo si `build` pasa y solo desde `main` |

## 3. Imagen en GHCR

- Página del paquete: https://github.com/drueda-ops/asir2devops-cicd/pkgs/container/asir2devops-cicd
- Referencia de la imagen: `ghcr.io/drueda-ops/asir2devops-cicd:latest`

```bash
docker pull ghcr.io/drueda-ops/asir2devops-cicd:latest
```

![Paquete en GHCR](docs/capturas/02-ghcr.png)

## 4. Prueba de despliegue

**Contenedores en el VPS** tras el despliegue automático (`~/stacks/ghcicd`):

```text
$ docker compose ps
NAME    IMAGE                                         STATUS
caddy   caddy:2                                       Up
web     ghcr.io/drueda-ops/asir2devops-cicd:latest    Up (healthy)
db      postgres:17-alpine                            Up (healthy)
```

PostgreSQL solo publica `5432/tcp` dentro de la red de Docker: no es accesible desde Internet.

**La aplicación responde por HTTPS con la base de datos conectada:**

```text
$ curl https://asir2devops.com/health
{
  "status": "ok",
  "db": "ok"
}

$ curl https://api.asir2devops.com/tareas?completada=false
[ ... tareas pendientes en JSON ... ]
```

**Despliegue continuo:** se modificó la cabecera en `app/templates/base.html`, se hizo `git push` a `main` y, sin entrar en el VPS, el cambio quedó publicado en https://asir2devops.com conservando las tareas existentes (volumen `pgdata`).

<!-- RELLENAR: commit del cambio -->
Commit del cambio: https://github.com/drueda-ops/asir2devops-cicd/commit/XXXXXXX

![Contenedores en el VPS](docs/capturas/03-docker-ps.png)
![Web en producción con HTTPS](docs/capturas/04-web-https.png)
![API en api.asir2devops.com](docs/capturas/05-api.png)

## 5. Prueba de que el pipeline frena

Se provocó un fallo a propósito en el código: el endpoint `POST /api/tareas` devuelve `200` en lugar de `201`, lo que rompe el test `test_api_crud_completo`.

```diff
-    return tarea.to_dict(), 201, {"Location": url_for("api.obtener", id=tarea.id)}
+    return tarea.to_dict(), 200, {"Location": url_for("api.obtener", id=tarea.id)}
```

**Resultado:**

- `test` falla en rojo (pytest: `assert 200 == 201`).
- `build` y `deploy` **no se ejecutan** (aparecen como *skipped*): no se publica imagen nueva en GHCR.
- Producción sigue funcionando con la versión anterior: `curl https://asir2devops.com/health` sigue devolviendo `"db": "ok"`.

<!-- RELLENAR: URL de la ejecución en rojo -->
Ejecución fallida: https://github.com/drueda-ops/asir2devops-cicd/actions/runs/XXXXXXXXXX

![Pipeline detenido en test](docs/capturas/06-pipeline-rojo.png)
![Detalle del test fallido](docs/capturas/07-test-fallido.png)

Después se deshizo el cambio con `git revert` y el pipeline volvió a quedar en verde.

<!-- RELLENAR: URL de la ejecución en verde tras el revert -->
Ejecución tras el revert: https://github.com/drueda-ops/asir2devops-cicd/actions/runs/XXXXXXXXXX
