"""Pruebas de la tabla del ranking (parte 3 de la pieza).

PowerShell:  .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pieza_dispersiones import RAIZ, cargar_config, leer_datos  # noqa: E402
from pieza_ranking import (  # noqa: E402
    asignar_letras, filas_ranking, fmt_contrato, fmt_valor, generar, leer_metricas_rol,
    notas_de, superados_por,
)


def fila(nombre, estado, score, rank=None, rank_eq=None, nota=None, flags=None):
    return {"name": nombre, "estado": estado, "score_adjusted": score, "rank": rank,
            "rank_equivalente": rank_eq, "nota": nota, "review_flags": flags}


def datos() -> pd.DataFrame:
    return pd.DataFrame([
        fila("Ref", "referencia", 71.0),
        fila("C1", "candidato", 80.0, rank=1),
        fila("C2", "candidato", 75.0, rank=2),
        fila("C3", "candidato", 60.0, rank=3),
        fila("SinScore", "candidato", None),
        fila("E1", "excluido_scouting", 82.0, rank_eq=1, nota="* zurdo"),
        fila("E9", "excluido_scouting", 10.0, rank_eq=9, nota="* zurdo"),
        fila("Compa", "companero", 90.0, rank_eq=1),
    ])


class TestRanking(unittest.TestCase):
    def test_filas_top_con_excluidos_intercalados(self):
        filas = filas_ranking(datos(), top=2)
        self.assertEqual(list(filas["name"]), ["E1", "C1", "C2"])
        self.assertEqual(list(filas["puesto"]), ["1*", "1", "2"])
        self.assertEqual(list(filas["es_excluido"]), [True, False, False])

    def test_sin_excluidos_ni_companeros(self):
        filas = filas_ranking(datos(), top=3, incluir_excluidos=False)
        self.assertEqual(list(filas["name"]), ["C1", "C2", "C3"])

    def test_superados_por_solo_cuenta_candidatos(self):
        self.assertEqual(superados_por(datos(), 71.0), 2)  # C1 y C2; no E1 ni Compa

    def test_notas_y_letras(self):
        df = datos().assign(review_flags=[None, "a; b", None, None, None, None, None, None])
        self.assertEqual(notas_de(df.iloc[5]), ["zurdo"])
        letras, indice = asignar_letras(df.iloc[[1, 5, 6]])
        self.assertEqual(letras, ["a,b", "c", "c"])  # la misma nota repite la letra
        self.assertEqual(indice, {"a": "a", "b": "b", "zurdo": "c"})

    def test_formatos(self):
        self.assertEqual(fmt_valor(7_200_000), "7,2 M€")
        self.assertEqual(fmt_valor(530_000), "530 mil €")
        self.assertEqual(fmt_valor(float("nan")), "s/d")
        self.assertEqual(fmt_contrato("2027-12-31"), "12/2027")
        self.assertEqual(fmt_contrato(float("nan")), "s/d")

    def test_metricas_del_rol(self):
        cfg = cargar_config()
        ruta = RAIZ / cfg["ranking"]["rol"]
        if not ruta.exists():
            self.skipTest(f"falta la copia del rol: {ruta}")
        metricas = leer_metricas_rol(ruta)
        self.assertEqual(len(metricas), 14)
        self.assertEqual(sum(m["peso"] for m in metricas), 24)
        self.assertIn("pct_errorLeadToShot+errorLeadToGoal_p90", [m["pct"] for m in metricas])
        self.assertTrue(next(m for m in metricas if m["clave"] == "dribbledPast_p90")["invertida"])

    def test_tabla_real(self):
        cfg = cargar_config()
        ruta = RAIZ / cfg["csv"]
        if not ruta.exists():
            self.skipTest(f"falta la copia de datos: {ruta}")
        df = leer_datos(ruta)
        filas = filas_ranking(df, cfg["ranking"]["top"])
        cand = filas[~filas["es_excluido"]]
        self.assertEqual(sorted(cand["rank"].astype(int)), list(range(1, 16)))
        self.assertTrue(filas["score_adjusted"].is_monotonic_decreasing)
        self.assertFalse((filas["estado"] == "companero").any())
        with tempfile.TemporaryDirectory() as tmp:
            png, csv = generar(df, cfg, Path(tmp))
            self.assertGreater(png.stat().st_size, 50_000)
            salida = pd.read_csv(csv, encoding="utf-8-sig")
            ref = salida[salida["puesto"] == "Ref."]
            self.assertEqual(list(ref["jugador"]), ["Lautaro Di Lollo"])
            # Debajo de Di Lollo: las menciones de seleccion.toml (por ahora, Gómez).
            menciones = salida.iloc[len(filas) + 1:]
            self.assertIn("Gustavo Gómez", list(menciones["jugador"]))
            self.assertTrue(menciones["notas"].str.contains("mención del autor").all())


if __name__ == "__main__":
    unittest.main()
