"""Pruebas de los radares (parte 5 de la pieza).

PowerShell:  .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""

import math
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pieza_dispersiones import RAIZ, cargar_config, leer_datos  # noqa: E402
from pieza_radares import fmt_real, generar, percentiles, slug, valor_real  # noqa: E402
from seleccion import filas_con_decision, leer_seleccion  # noqa: E402


class TestRadares(unittest.TestCase):
    def test_valor_real_suma_errores_y_respeta_faltantes(self):
        fila = pd.Series({"errorLeadToShot_p90": 0.1, "errorLeadToGoal_p90": 0.05,
                          "goals_p90": 0.2, "aerialDuelsWonPercentage": 72.15})
        self.assertAlmostEqual(valor_real(fila, "errorLeadToShot+errorLeadToGoal_p90"), 0.15)
        self.assertAlmostEqual(valor_real(fila, "goals_p90"), 0.2)
        sin_dato = pd.Series({"errorLeadToShot_p90": 0.1, "errorLeadToGoal_p90": None})
        self.assertTrue(math.isnan(valor_real(sin_dato, "errorLeadToShot+errorLeadToGoal_p90")))
        self.assertTrue(math.isnan(valor_real(fila, "clearances_p90")))

    def test_formatos(self):
        self.assertEqual(fmt_real(72.16, "aerialDuelsWonPercentage"), "72,2 %")
        self.assertEqual(fmt_real(3.826, "aerialDuelsWon_p90"), "3,83")
        self.assertEqual(fmt_real(float("nan"), "goals_p90"), "s/d")

    def test_slug(self):
        self.assertEqual(slug("Francisco Álvarez"), "alvarez")
        self.assertEqual(slug("Santiago Núñez"), "nunez")
        self.assertEqual(slug("Lucas Martínez Quarta"), "martinez_quarta")
        self.assertEqual(slug("Vinicius"), "vinicius")

    def test_percentiles_en_orden_de_metricas(self):
        metricas = [{"pct": "pct_a"}, {"pct": "pct_b"}]
        p = percentiles(pd.Series({"pct_a": 10.0, "pct_b": None}), metricas)
        self.assertEqual(p[0], 10.0)
        self.assertTrue(math.isnan(p[1]))

    def test_radares_reales(self):
        cfg = cargar_config()
        ruta_csv = RAIZ / cfg["csv"]
        ruta_sel = RAIZ / cfg["ranking"]["seleccion"]
        if not (ruta_csv.exists() and ruta_sel.exists()):
            self.skipTest("falta la copia de datos o seleccion.toml")
        df = leer_datos(ruta_csv)
        sel = leer_seleccion(ruta_sel)
        decisiones = cfg["radares"].get("decisiones", ["elegido"])
        esperados = sum(len(filas_con_decision(sel, df, d)) for d in decisiones)
        with tempfile.TemporaryDirectory() as tmp:
            rutas = generar(df, cfg, Path(tmp))
            fichas = [r for r in rutas if r.name.startswith("04_radar_")]
            self.assertEqual(len(fichas), esperados)
            self.assertEqual(len({r.name for r in fichas}), len(fichas))  # sin nombres repetidos
            for r in rutas:
                self.assertGreater(r.stat().st_size, 50_000)
            nombres = [r.name for r in rutas]
            if cfg["radares"].get("resumen", True):
                self.assertIn("04_radares_resumen.png", nombres)
            if "mencion" in decisiones:  # Gómez es mención: tiene ficha y va en la grilla del resto
                self.assertIn("04_radar_gomez.png", nombres)
                self.assertTrue(any(n.startswith("04_radares_resumen_resto") for n in nombres))


if __name__ == "__main__":
    unittest.main()
