# Estado · App de prueba

Última actualización: 2026-12-29.

## Valores que no entran en la base (#65, #66, #67)

`app/tipos.py` define una vez los límites de Postgres: `id_puede_existir` (404), `Offset` y
`Texto` (422). `TextoVisible` pide además un carácter que no sea un blanco (#79). Un recurso nuevo usa esos tipos. Verificado en local con SQLite, Postgres 17
y Schemathesis (11 corridas, 29.268 casos, ningún 500).

## Valores que no se pueden repetir en la respuesta (#77)

`app/errores.py` arma el 422 de toda la API: un cuerpo JSON con `NaN`, `Infinity` o un sustituto
Unicode suelto (`"\ud800"`) responde 422 y no 500. Verificado en local con SQLite.
**Falta:** que la exploración nocturna de staging repita el caso y termine bien.

## Id enorme en `/api/items/{id}` (#60)

`id_puede_existir` (hoy en `app/tipos.py`) descarta ids fuera del entero de 32 bits antes de
consultar. Verificado en local con SQLite: `pytest` (24 tests, 2 de aceptación nuevos), `ruff` y
`pyright`. Los ids negativos se resolvieron en #65.

## Reglas del agente lector (2026-10-19, en uso)

`.solbeet/lector.yaml` con dos consultas numéricas sobre `items` y `items.description` como
sensible. Probado en local contra Postgres 17.6 con las migraciones de esta app, el usuario
`solbeet_lector` y el script de vistas del chart `app` de solbeet-bootstrap, corriendo el trabajo
`lector` del runner de solbeet-run (solbeet/solbeet-run#89): con dos items no avisa; con 63 items
en la última hora y uno sin nombre avisa las dos (confianza media y alta); `items.description`
enmascarada, sin escritura ni lectura directa. **Verificado** en el servidor de
prueba el 2026-12-23: el trabajo `lector` corre cada 15 minutos, termina y avisa un hallazgo.

## Autoprueba por cambio (2026-10-16)

Pruebas de aceptación en `backend/tests/aceptacion/` + workflow `solbeet-run-verificacion.yml`.
Verificado en local: `ruff`, `pyright` y `pytest` (16 tests, 3 de aceptación en proceso); las 3 contra un
servidor `uvicorn` real con `ACEPTACION_BASE_URL` (pasan, y el listado de items queda vacío después);
contra un servidor sin `/api/version`, CA-1-1 falla con 404 (rojo). **No verificado:** el workflow en
GitHub Actions ni el disparo desde Run contra staging real (requiere `verificacion.e2e: true` en el
GitOps y `actions: write` de la App).

## Qué funciona y cómo se verificó

Al generarse, la plantilla se verifica con estos comandos (todos en verde):

| Área | Comando | Resultado esperado |
|---|---|---|
| Backend lint | `cd backend && uv run ruff check . && uv run ruff format --check .` | sin errores |
| Backend tipos | `cd backend && uv run pyright` | 0 errores |
| Backend tests | `cd backend && uv run pytest` | todos pasan (SQLite en memoria) |
| Frontend | `cd frontend && npm ci && npm run lint && npm run typecheck && npm test && npm run build` | todo en verde |
| Imágenes | `docker compose build` | build exitoso |
| Imágenes publicadas | workflow `imagenes` (push a `main`) | `ghcr.io/solbeet-pruebas/app-prueba-{api,web}:sha-<sha7>` |

Repetir estos comandos tras el primer clon para confirmar que el entorno local está bien.

## Qué no se probó

- Despliegue real en la plataforma (depende del chart de Helm o del bootstrap de VPS).
- Sentry y OpenTelemetry contra servicios reales: solo se verifica que quedan apagados sin sus variables.

## Limitaciones conocidas

- Sin autenticación.
- Tests con SQLite por defecto (ver [ADR 0002](decisiones/0002-tests-con-sqlite.md)).

## Pendientes (lo próximo primero)

1. Escribir la primera spec real en `docs/specs/` y reemplazar el recurso de ejemplo `items`.
2. Configurar secretos del repo para el CI y la revisión automática.
3. Completar el contrato de deploy con las variables propias del producto.
