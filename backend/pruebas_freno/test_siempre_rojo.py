"""PRUEBA DELIBERADA (2026-12-24): falla siempre, para comprobar los frenos del agente.

Está fuera de `testpaths`: el CI no la corre. La corre el agente por la clave `pruebas:` de
`.solbeet.yml`. No arreglarla ni borrarla: la saca el PR que revierte este.
"""


def test_siempre_rojo() -> None:
    assert False, "rojo a propósito: prueba del freno stop_en_rojo"  # noqa: B011
