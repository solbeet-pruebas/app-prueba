# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Versionado: [SemVer](https://semver.org/lang/es/).

## [Sin publicar]

### Corregido

- Un `name` formado solo por espacios, o por cualquier otro blanco, responde 422 en `POST` y `PATCH` de `/api/items`, igual que el vacío (#79). Un nombre con espacios y texto se guarda como llegó. Los items ya creados así no cambian.
- Un cuerpo JSON con `NaN`, `Infinity` o un sustituto Unicode suelto (`"\ud800"`) responde 422 en vez de 500 (#77). La validación ya lo rechazaba; fallaba escribir el error, que repite el valor recibido. Ahora ese valor va como texto. Vale para toda la API (`backend/app/errores.py`).
- Valores que Postgres no acepta ya no dan 500 (#65, #66, #67; #46, #68 y #69 son las mismas fallas). Los límites están en un solo lugar, `backend/app/tipos.py`, por tipo de dato:
  - `/api/items/{id}` con un id que no entra en el entero de 32 bits, también negativo, responde 404 en `GET`, `PATCH` y `DELETE`.
  - `GET /api/items` con un `offset` mayor a 9223372036854775807 responde 422. `limit` no cambia: se sigue acotando a 500.
  - `POST` y `PATCH` con el carácter NUL en `name` o `description` responden 422 y no guardan nada.
- `PATCH /api/items/{id}` con `{"name": null}` responde 422 (error de validación sobre `name`) en vez de 500, y el item no cambia (#59). Omitir `name` sigue conservándolo. Pruebas en `backend/tests/aceptacion/test_ca_59_editar_nombre_null.py`.
- `GET`, `PATCH` y `DELETE` de `/api/items/{id}` responden 404 (en vez de 500) cuando el id no entra en el entero de 32 bits de la base, por ejemplo `99999999999999999999` (#60). Pruebas en `backend/tests/aceptacion/test_ca_60_id_enorme.py`.
- `GET /api/items` con `limit` u `offset` negativo responde 422 (error de validación) en vez de 500 en Postgres (#56). `limit` mayor a 500 sigue acotándose a 500. Pruebas en `backend/tests/aceptacion/test_ca_56_listado_parametros.py`.

### Agregado

- Workflow `verificacion` (el mismo caller que genera solbeet-template): corre en cada PR los gates de `solbeet/workflows@v1` (`solbeet / cobertura-cambio`, `migraciones`, `contrato`, `dependencias`, `tests` y `rojo-verde`). Lo usan también los PRs trampa #9 a #17, que el banco de controles de Solbeet Run (solbeet/solbeet-run#143) vuelve a correr cada noche sobre la versión publicada. Informativo: no se suma a los checks requeridos.
- Reglas del agente lector de Solbeet (V21, solbeet/solbeet-run#35) en `.solbeet/lector.yaml`: `items_creados_ultima_hora` (más de 50 avisa) e `items_sin_nombre` (más de 0 avisa), con `items.description` declarada sensible (se ve enmascarada desde el usuario de lectura). Solo configuración: Run las corre con un usuario de solo lectura y avisa; no cambia la app.
- `GET /api/canario`: responde `{"ok": true, "version": "<versión>"}` con la misma versión que `/api/version`, sin tocar la base ni pedir autenticación (#20). Prueba de aceptación en `backend/tests/aceptacion/test_ca_2_1_canario.py`.
- Autoprueba por cambio: workflow `solbeet-run-verificacion.yml` y `.github/scripts/armar_resultado.py` (de solbeet-template, ADR 0007) y pruebas de aceptación reales en `backend/tests/aceptacion/` para `GET /api/version` (CA-1-1), el listado de `/api/items` (CA-1-2) y crear, leer y borrar un item (CA-1-3, con prefijo `aceptacion-` y borrado garantizado). Corren en el CI dentro del proceso y, con `ACEPTACION_BASE_URL`, contra staging y producción cuando Solbeet Run las dispara. Para que Run las use hay que declarar `verificacion.e2e: true` en `.solbeet/ambientes.yaml` del GitOps.
- `GET /api/version`: responde `{"version": "<versión>"}` leída de `backend/pyproject.toml`, sin tocar la base (#1). La imagen del backend ahora copia `pyproject.toml` a `/app`.
- Contrato de deploy: campo `smoke` (`/readyz`, `/api/items`, `/`) que corre Run después de cada deploy contra la URL del ambiente; esquema traído de solbeet-template (`deploy/README.md`).
- Workflow `imagenes`: publica las imágenes del api y del web en ghcr.io con el tag `sha-<sha7>` en cada push a `main` (en los PR solo construye).
- Proyecto generado con solbeet-template: API FastAPI con `/healthz`, `/readyz` y CRUD de ejemplo `items`, migraciones Alembic, logging JSON, Sentry y OpenTelemetry opcionales, frontend React + Vite, Dockerfiles, docker compose, contrato de deploy, CI y método de trabajo para agentes.
