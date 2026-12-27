---
status: accepted
date: 2026-12-24
decision-makers: agente:construir@1.5.0
solbeet-espejo: registro
solbeet-id: DEC-2026-0001
solbeet-registro: drg_01a2a83f7883681be42023e53745
solbeet-tipo: tecnica
solbeet-modo: delegada_al_agente
solbeet-elegida: A
solbeet-puerta: dos_vias
solbeet-zona: media
solbeet-origen: construir
solbeet-necesidad: solbeet-pruebas/app-prueba#60
solbeet-hash: af0388eeb23935952a38975cafaf73c29f7f2f0b39d4b97749bc58af63c3495a
---

# ¿Qué ids se tratan como inexistentes?

> Espejo de la decisión DEC-2026-0001 del registro de decisiones de Solbeet, generado por Run. Manda el registro: si este archivo difiere, el conciliador lo avisa en el PR. No lo edites a mano.

## Contexto y problema

¿Qué ids se tratan como inexistentes?

Define qué ids responden 404 en vez de 500.

Rige sobre: `backend/app/items/**`

## Opciones consideradas

- A. Mayores a 2147483647 (rango de la columna) (recomendada): Cubre todo id que Postgres no puede consultar por exceso.
- B. Solo ids con más de N dígitos: Deja fallar ids entre 2147483648 y N.
- N. No hacer nada: Sigue el 500.

## Decisión

Elegida: «A. Mayores a 2147483647 (rango de la columna)».

Por qué: Es el límite real de la columna Integer de Postgres y un revert del PR lo deshace.

La decidió el agente (`delegada_al_agente`) · puerta de dos vías · zona media

## Más información

- Necesidad: solbeet-pruebas/app-prueba#60
- Recomendada por: agente:construir@1.5.0
