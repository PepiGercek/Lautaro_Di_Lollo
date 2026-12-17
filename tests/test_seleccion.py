"""Pruebas del control de config/seleccion.toml.

PowerShell:  .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pieza_dispersiones import RAIZ, leer_datos  # noqa: E402
from seleccion import filas_con_decision, leer_seleccion, validar_seleccion  # noqa: E402


def datos() -> pd.DataFrame:
    return pd.DataFrame([
        {"sofascore_id": 1, "name": "Uno", "estado": "candidato", "rank": 1.0,
         "rank_equivalente": None},
        {"sofascore_id": 2, "name": "Dos", "estado": "excluido_scouting", "rank": None,
         "rank_equivalente": 2.0},
        {"sofascore_id": 3, "name": "Tres", "estado": "candidato", "rank": 68.0,
         "rank_equivalente": None},
    ])


def sel(*jugadores) -> dict:
    return {"contexto": {}, "jugador": list(jugadores)}


class TestSeleccion(unittest.TestCase):
    def test_valida_sin_errores(self):
        avisos = validar_seleccion(sel(
            {"nombre": "Uno", "sofascore_id": 1, "puesto": 1, "decision": "elegido"},
            {"nombre": "Tres", "sofascore_id": 3, "puesto": 68, "decision": "mencion",
             "justificacion": "suena"},
            {"nombre": "Dos", "sofascore_id": 2, "puesto": 2, "decision": ""},
        ), datos())
        self.assertEqual(avisos, [])

    def test_excluido_sin_justificacion_es_error(self):
        with self.assertRaisesRegex(ValueError, "falta la justificación"):
            validar_seleccion(sel({"nombre": "Uno", "sofascore_id": 1, "decision": "excluido",
                                   "justificacion": "  "}), datos())

    def test_decision_desconocida_es_error(self):
        with self.assertRaisesRegex(ValueError, "no válida"):
            validar_seleccion(sel({"nombre": "Uno", "sofascore_id": 1,
                                   "decision": "Elegido"}), datos())

    def test_id_inexistente_o_repetido_es_error(self):
        with self.assertRaisesRegex(ValueError, "no está en el CSV"):
            validar_seleccion(sel({"nombre": "X", "sofascore_id": 99, "decision": ""}), datos())
        with self.assertRaisesRegex(ValueError, "repetido"):
            validar_seleccion(sel({"nombre": "Uno", "sofascore_id": 1, "decision": ""},
                                  {"nombre": "Uno", "sofascore_id": 1, "decision": ""}), datos())

    def test_puesto_distinto_es_aviso(self):
        avisos = validar_seleccion(sel({"nombre": "Uno", "sofascore_id": 1, "puesto": 5,
                                        "decision": ""}), datos())
        self.assertEqual(len(avisos), 1)
        self.assertIn("5.º", avisos[0])

    def test_filas_con_decision(self):
        s = sel({"nombre": "Dos", "sofascore_id": 2, "decision": "mencion", "justificacion": "a"},
                {"nombre": "Uno", "sofascore_id": 1, "decision": "elegido"})
        menc = filas_con_decision(s, datos(), "mencion")
        self.assertEqual(list(menc["name"]), ["Dos"])
        self.assertEqual(list(menc["puesto"]), ["2*"])
        self.assertEqual(list(menc["justificacion"]), ["a"])

    def test_seleccion_real(self):
        ruta_sel = RAIZ / "config" / "seleccion.toml"
        ruta_csv = RAIZ / "data" / "origen" / "candidatos_di_lollo_graficos.csv"
        if not (ruta_sel.exists() and ruta_csv.exists()):
            self.skipTest("falta seleccion.toml o la copia de datos")
        s = leer_seleccion(ruta_sel)
        avisos = validar_seleccion(s, leer_datos(ruta_csv))
        self.assertEqual(avisos, [], "\n".join(avisos))
        self.assertEqual(s["contexto"].get("objetivo"), "Tiene que ser el central titular de Boca")


if __name__ == "__main__":
    unittest.main()
