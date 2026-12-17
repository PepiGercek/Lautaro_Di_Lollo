"""Lectura y control de config/seleccion.toml (parte 4 de la pieza: la selección del autor).

Lo usan la tabla del ranking (menciones) y los radares (elegidos). Las decisiones y las
justificaciones las escribe el autor; este módulo solo las lee y controla que sean coherentes
con el CSV. No completa ni cambia ningún texto.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import pandas as pd

DECISIONES = {"elegido", "excluido", "mencion", ""}


def leer_seleccion(ruta: Path) -> dict:
    with ruta.open("rb") as archivo:
        sel = tomllib.load(archivo)
    sel.setdefault("contexto", {})
    sel.setdefault("jugador", [])
    return sel


def _puesto_csv(fila: pd.Series) -> int | None:
    for col in ("rank", "rank_equivalente"):
        if pd.notna(fila.get(col)):
            return int(fila[col])
    return None


def validar_seleccion(sel: dict, df: pd.DataFrame) -> list[str]:
    """Controla la selección contra el CSV. Errores -> ValueError; diferencias menores -> avisos.

    Errores: decisión desconocida, excluido o mención sin justificación, sofascore_id repetido o
    que no está en el CSV. Aviso: el puesto escrito no coincide con el del CSV (puede haber
    cambiado el ranking).
    """
    errores, avisos, vistos = [], [], set()
    ids = df.set_index("sofascore_id")
    for j in sel["jugador"]:
        nombre, sid, dec = j.get("nombre", "?"), j.get("sofascore_id"), j.get("decision", "")
        if dec not in DECISIONES:
            errores.append(f"{nombre}: decisión «{dec}» no válida (usar elegido, excluido, "
                           "mencion o dejar vacía)")
        if dec in ("excluido", "mencion") and not str(j.get("justificacion", "")).strip():
            errores.append(f"{nombre}: falta la justificación (es obligatoria si es {dec})")
        if sid in vistos:
            errores.append(f"{nombre}: sofascore_id {sid} repetido")
        vistos.add(sid)
        if sid not in ids.index:
            errores.append(f"{nombre}: sofascore_id {sid} no está en el CSV")
            continue
        puesto = _puesto_csv(ids.loc[sid])
        if j.get("puesto") is not None and puesto is not None and j["puesto"] != puesto:
            avisos.append(f"{nombre}: en seleccion.toml figura {j['puesto']}.º y en el CSV "
                          f"{puesto}.º (¿cambió el ranking?)")
    if errores:
        raise ValueError("Errores en seleccion.toml:\n  - " + "\n  - ".join(errores))
    return avisos


def filas_con_decision(sel: dict, df: pd.DataFrame, decision: str) -> pd.DataFrame:
    """Filas del CSV de los jugadores con esa decisión, en el orden del archivo.

    Agrega `justificacion` (texto del autor) y `puesto` (texto: el del CSV, con * si es un
    excluido por scouting).
    """
    elegidos = [j for j in sel["jugador"] if j.get("decision") == decision]
    filas = []
    for j in elegidos:
        fila = df[df["sofascore_id"] == j["sofascore_id"]].iloc[0].copy()
        fila["justificacion"] = j.get("justificacion", "")
        puesto = _puesto_csv(fila)
        asterisco = "*" if fila["estado"] == "excluido_scouting" else ""
        fila["puesto"] = f"{puesto}{asterisco}" if puesto is not None else "s/r"
        filas.append(fila)
    return pd.DataFrame(filas)
