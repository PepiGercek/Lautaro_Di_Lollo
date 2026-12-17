"""Pruebas del análisis de sensibilidad, independientes de la base de origen."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pieza_sensibilidad as sens  # noqa: E402


class TestSensibilidad(unittest.TestCase):
    def test_grupos_y_minutos_del_rol(self):
        rol = "pool:\n  min_minutes: 900\nteammates:\n  min_minutes: 300\n"
        self.assertEqual(sens._campo(sens._seccion(rol, "pool"), "min_minutes"), "900")
        busqueda = "league_groups: [uno, dos]\nexclude_leagues: [B]"
        catalogo = "groups:\n  uno:\n    - A\n    - B\n  dos:\n    - A\n    - C  # excluir comentario"
        self.assertEqual(sens._ligas(busqueda, catalogo), ["A", "C"])

    def test_z_por_liga_inversion_y_datos_faltantes(self):
        grupo = pd.DataFrame({"league": ["A", "A", "B", "B"], "minutesPlayed": [90] * 4,
                              "p": [2, 4, 9, 9], "q": [0, 0, 0, 0]})
        candidatos = pd.DataFrame({"league": ["A", "A", "B", "A"], "minutesPlayed": [45, 90, 90, 0],
                                   "p": [1, 1, 5, 1], "q": [1, np.nan, 2, 1]})
        z = sens.estandarizar(candidatos, grupo, [{"clave": "p+q_p90", "invertida": True}])
        np.testing.assert_allclose(z[:4, 0], [-1, np.nan, np.nan, np.nan])
        np.testing.assert_allclose(z[4:, 0], [1, -1, np.nan, np.nan])

    def test_cobertura_se_recalcula_y_no_imputa_ceros(self):
        z = np.array([[1., np.nan], [-1., -1.], [0., 0.], [1., 1.]])
        bajo = sens.puntuar(z, np.array([3., 1.]), .8, np.ones(1))
        self.assertEqual(bajo[1][0], .75)
        self.assertTrue(np.isnan(bajo[-1][0]))
        suficiente = sens.puntuar(z, np.array([4., 1.]), .8, np.ones(1))
        # El candidato empata con uno de los tres del grupo y supera a dos.
        np.testing.assert_allclose(np.ravel(suficiente), [1., .8, 83.3, 83.3])

    def test_percentil_rango_medio_y_coeficiente(self):
        # Un candidato frente a cuatro centrales con dos empates.
        z = np.array([[0.], [-1.], [0.], [0.], [1.]])
        _, _, pct, score = sens.puntuar(z, np.ones(1), .8, np.array([.81]))
        self.assertEqual(pct[0], 50.)
        self.assertEqual(score[0], 40.5)

    def test_desempate_por_minutos_y_ausencias(self):
        puestos = sens.ordenar(np.array([60., 60., np.nan, 55.]), np.array([90, 180, 300, 400]))
        np.testing.assert_array_equal(puestos, [2, 1, 0, 3])

    def test_spearman_sobre_candidatos_comunes(self):
        base = np.array([1, 2, 3, 0])
        self.assertEqual(sens.spearman(base, np.array([1, 3, 4, 2])), 1.)
        self.assertEqual(sens.spearman(base, np.array([4, 3, 1, 2])), -1.)
        self.assertEqual(sens.spearman(base, np.array([1, 4, 3, 2])), .5)
        with self.assertRaises(ValueError):
            sens.spearman(base, np.array([1, 0, 0, 2]))

    def test_se_detiene_ante_diferencias_con_el_csv(self):
        datos = pd.DataFrame({"name": ["A"], "rank": [1], "score_0_100": [50.],
                              "score_adjusted": [40.5], "score_raw": [0.], "score_weight_coverage": [1.]})
        base = np.array([[0.], [1.], [50.], [40.5]])
        sens.validar_base(datos, base, np.array([1]))
        with self.assertRaisesRegex(ValueError, "rank"):
            sens.validar_base(datos, base, np.array([2]))
        datos.loc[0, "score_raw"] = np.nan
        with self.assertRaisesRegex(ValueError, "score_raw"):
            sens.validar_base(datos, base, np.array([1]))

    @patch.object(sens, "N_SIM", 32)
    def test_dirichlet_reproducible_con_pesos_normalizados(self):
        z = np.array([[1., -1.], [-1., 1.], [.1, .1]] * 2)
        args = .8, np.ones(3), np.array([1, 2, 3]), np.array([3, 2, 1])
        a, ra = sens.simular(z, np.ones(2), *args)
        b, rb = sens.simular(z, np.array([12., 12.]), *args)
        np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(ra, rb)
        self.assertGreater(len(np.unique(a, axis=0)), 1)
        np.testing.assert_array_equal(np.sort(a, axis=1), np.tile([1, 2, 3], (32, 1)))
        with self.assertRaises(ValueError):
            sens.simular(z, np.array([0., 1.]), *args)

    def test_frecuencias_sobre_todas_las_simulaciones(self):
        df = pd.DataFrame([{"rank": np.nan, "sofascore_id": 123, "name": "A", "current_team": "B",
                            "league": "L", "season_label": "T", "minutesPlayed": 900,
                            "score_adjusted": np.nan}])
        fila = sens.resumir(df, np.array([[3], [10], [0], [11]]), [1., .5, .5, 1.]).iloc[0]
        self.assertEqual((fila.con_score, fila.pct_top3, fila.pct_top10), (3, 25., 50.))
        self.assertTrue(pd.isna(fila.puesto_original))
        self.assertEqual(fila.spearman_mediana_global, .75)


if __name__ == "__main__":
    unittest.main()
