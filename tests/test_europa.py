"""Pruebas de la sección "Alternativas en Europa".

PowerShell:  .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pieza_dispersiones import RAIZ, cargar_config, leer_datos  # noqa: E402
from pieza_europa import (  # noqa: E402
    filas_europa, generar, ligas_sin_jugadores, nota_coeficiente, nota_fila,
)

LIGAS = ["Serie A", "La Liga", "Ligue 1"]
ESTADOS = ["candidato", "excluido_scouting", "seguimiento"]


def fila(nombre, estado, liga, score, rank=None, rank_eq=None, nota=None, club="X",
         club_stats="X", coef=0.9):
    return {"name": nombre, "estado": estado, "league": liga, "score_adjusted": score,
            "rank": rank, "rank_equivalente": rank_eq, "nota": nota, "current_team": club,
            "stats_team": club_stats, "league_coefficient": coef}


def datos() -> pd.DataFrame:
    return pd.DataFrame([
        fila("Ref", "referencia", "Argentina Liga Profesional", 71.0, coef=0.81),
        fila("C1", "candidato", "Serie A", 60.0, rank=20),
        fila("C2", "candidato", "La Liga", 50.0, rank=30, club="Nuevo", club_stats="Viejo",
             coef=0.91),
        fila("E1", "excluido_scouting", "La Liga", 55.0, rank_eq=25, nota="* zurdo", coef=0.91),
        fila("S1", "seguimiento", "Serie A", 75.0, rank_eq=2, nota="* sonó en Boca"),
        fila("Arg", "candidato", "Argentina Liga Profesional", 80.0, rank=1, coef=0.81),
        fila("Peru", "candidato", "Peru Liga 1", 40.0, rank=90, coef=0.65),
        fila("Compa", "companero", "Serie A", 90.0),
    ])


class TestEuropa(unittest.TestCase):
    def test_filtra_liga_y_estado_y_ordena_por_score(self):
        f = filas_europa(datos(), LIGAS, ESTADOS)
        self.assertEqual(list(f["name"]), ["S1", "C1", "E1", "C2"])
        self.assertEqual(list(f["puesto"]), ["2*", "20", "25*", "30"])
        self.assertEqual(list(f["con_asterisco"]), [True, False, True, False])

    def test_club_distinto_va_a_la_nota(self):
        f = filas_europa(datos(), LIGAS, ESTADOS).set_index("name")
        self.assertTrue(f.loc["C2", "otro_club"])
        self.assertFalse(f.loc["C1", "otro_club"])
        self.assertEqual(nota_fila(f.loc["C2"]), "métricas con Viejo")
        self.assertEqual(nota_fila(f.loc["E1"]), "zurdo")

    def test_ligas_sin_jugadores(self):
        f = filas_europa(datos(), LIGAS, ESTADOS)
        self.assertEqual(ligas_sin_jugadores(f, LIGAS), ["Ligue 1"])

    def test_nota_coeficiente_con_ejemplo(self):
        notas = nota_coeficiente(datos(), LIGAS)
        texto = " ".join(notas)
        self.assertIn("SU liga", texto)
        self.assertIn("Opta Power Rankings", texto)
        self.assertIn("60 × 0,9 = 54", texto)
        self.assertIn("60 × 0,65 = 39", texto)

    def test_real(self):
        cfg = cargar_config()
        ruta = RAIZ / cfg["csv"]
        if not ruta.exists():
            self.skipTest(f"falta la copia de datos: {ruta}")
        df = leer_datos(ruta)
        eu = cfg["europa"]
        f = filas_europa(df, eu["ligas"], eu["estados"])
        self.assertTrue(f["league"].isin(eu["ligas"]).all())
        self.assertTrue(f["estado"].isin(eu["estados"]).all())
        self.assertTrue(f["score_adjusted"].is_monotonic_decreasing)
        self.assertTrue(f.loc[f["con_asterisco"], "puesto"].str.endswith("*").all())
        with tempfile.TemporaryDirectory() as tmp:
            tabla, disp, csv = generar(df, cfg, Path(tmp))
            self.assertGreater(tabla.stat().st_size, 50_000)
            self.assertGreater(disp.stat().st_size, 50_000)
            salida = pd.read_csv(csv, encoding="utf-8-sig")
            self.assertEqual(len(salida), len(f) + 1)
            self.assertEqual(salida.iloc[-1]["jugador"], "Lautaro Di Lollo")


if __name__ == "__main__":
    unittest.main()
