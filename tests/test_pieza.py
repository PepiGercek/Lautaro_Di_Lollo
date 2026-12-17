"""Pruebas de las dispersiones de la pieza "¿Quién reemplaza a Di Lollo?".

PowerShell:  .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""

import math
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pieza_dispersiones import (  # noqa: E402
    RAIZ, abreviar, cargar_config, completar_p90, elegir_mejores, fecha_datos,
    generar_companeros, generar_dispersion, leer_datos, nota_promedio, promedios,
    validar_columnas,
)

PAR = {"clave": "prueba", "titulo": "Prueba", "x": "m1", "x_label": "M1 / 90",
       "y": "m2", "y_label": "M2, %", "invertir_x": False}


def fila(nombre, estado, rank, m1, m2, p1, p2, minutos=2000.0):
    return {"name": nombre, "estado": estado, "rank": rank, "m1": m1, "m2": m2,
            "pct_m1": p1, "pct_m2": p2, "minutesPlayed": minutos, "season_label": "2026",
            "league": "Liga de prueba",
            "stats_extracted_at_utc": "2026-12-11T14:02:51+00:00"}


def datos() -> pd.DataFrame:
    return pd.DataFrame([
        fila("Lautaro Di Lollo", "referencia", None, 3.0, 70.0, 90, 95),
        fila("Ana Uno", "candidato", 1, 1.0, 50.0, 10, 20),       # orden 15
        fila("Beto Dos", "candidato", 2, 2.0, 60.0, 80, 60),      # orden 70
        fila("Caro Tres", "candidato", 3, 4.0, 80.0, 90, 90),     # orden 90
        fila("Dani Cuatro", "candidato", 4, 3.0, None, 99, None), # sin dato: fuera
        fila("Excluido Top", "excluido_scouting", None, 9.0, 99.0, 100, 100),
        fila("Compa Boca", "companero", None, 5.0, 90.0, 100, 100, minutos=630.0),
    ])


class TestPieza(unittest.TestCase):
    def test_mejores_ordena_por_promedio_de_percentiles(self):
        mejores = elegir_mejores(datos(), PAR, 2)
        self.assertEqual(list(mejores["name"]), ["Caro Tres", "Beto Dos"])

    def test_mejores_solo_candidatos_y_con_dato(self):
        nombres = set(elegir_mejores(datos(), PAR, 50)["name"])
        self.assertEqual(nombres, {"Ana Uno", "Beto Dos", "Caro Tres"})

    def test_empate_lo_decide_el_rank(self):
        df = pd.DataFrame([fila("Zeta", "candidato", 9, 1, 1, 50, 50),
                           fila("Alfa", "candidato", 2, 1, 1, 50, 50)])
        self.assertEqual(list(elegir_mejores(df, PAR, 2)["name"]), ["Alfa", "Zeta"])

    def test_promedios_con_todos_los_candidatos_con_dato(self):
        prom = promedios(datos(), PAR)
        self.assertAlmostEqual(prom["x"][0], (1 + 2 + 4 + 3) / 4)
        self.assertEqual(prom["x"][1], 4)
        self.assertAlmostEqual(prom["y"][0], (50 + 60 + 80) / 3)
        self.assertEqual(prom["y"][1], 3)

    def test_abreviar(self):
        self.assertEqual(abreviar("Lautaro Di Lollo"), "L. Di Lollo")
        self.assertEqual(abreviar("Francisco Álvarez"), "F. Álvarez")
        self.assertEqual(abreviar("Vinicius"), "Vinicius")

    def test_genera_los_png(self):
        cfg = {"titulo_pieza": "Prueba", "top_n": 2, "minutos_minimos": 900}
        with tempfile.TemporaryDirectory() as tmp:
            for par in (PAR, {**PAR, "clave": "inv", "invertir_x": True}):
                r1 = generar_companeros(datos(), cfg, par, Path(tmp))
                r2 = generar_dispersion(datos(), cfg, par, Path(tmp))
                self.assertGreater(r1.stat().st_size, 10_000)
                self.assertGreater(r2.stat().st_size, 10_000)

    def test_completar_p90_solo_companeros_y_solo_vacias(self):
        df = pd.DataFrame([
            {"name": "Compa", "estado": "companero", "minutesPlayed": 900.0,
             "goles": 5.0, "goles_p90": None},
            {"name": "Cand", "estado": "candidato", "minutesPlayed": 900.0,
             "goles": 5.0, "goles_p90": None},
            {"name": "Compa2", "estado": "companero", "minutesPlayed": 900.0,
             "goles": 5.0, "goles_p90": 7.0},
        ])
        out, nombres = completar_p90(df, ["goles_p90"])
        self.assertAlmostEqual(out.loc[0, "goles_p90"], 0.5)
        self.assertTrue(math.isnan(out.loc[1, "goles_p90"]))  # candidato: no se toca
        self.assertEqual(out.loc[2, "goles_p90"], 7.0)         # ya tenía dato
        self.assertEqual(nombres, ["Compa"])
        self.assertTrue(math.isnan(df.loc[0, "goles_p90"]))   # no modifica la entrada

    def test_nota_promedio(self):
        par = {**PAR, "x_label": "Entradas / 90", "y_label": "Duelos en el piso ganados, %"}
        completa = nota_promedio({"x": (1.0, 152), "y": (60.0, 152)}, 152, par)
        self.assertIn("media de los 152 candidatos", completa)
        parcial = nota_promedio({"x": (1.0, 144), "y": (60.0, 152)}, 152, par)
        self.assertIn("(entradas: 144 de 152)", parcial)
        self.assertNotIn("duelos en el piso", parcial)

    def test_fecha_datos_muestra_rango(self):
        df = pd.DataFrame({"stats_extracted_at_utc": ["2026-12-11T10:00:00+00:00",
                                                      "2026-12-14T10:00:00+00:00"]})
        self.assertEqual(fecha_datos(df), "11/12/2026 a 14/12/2026")
        self.assertEqual(fecha_datos(df.iloc[:1]), "11/12/2026")

    def test_formula_p90_reproduce_el_csv_en_di_lollo(self):
        cfg = cargar_config()
        ruta = RAIZ / cfg["csv"]
        if not ruta.exists():
            self.skipTest(f"falta la copia de datos: {ruta}")
        df = leer_datos(ruta)
        ref = df[df["estado"] == "referencia"].copy()
        cols = [p[e] for p in cfg["par"] for e in ("x", "y") if p[e].endswith("_p90")]
        originales = ref[cols].iloc[0].copy()
        ref[cols] = float("nan")
        out, _ = completar_p90(ref, cols, estados=("referencia",))
        for col in cols:
            self.assertAlmostEqual(out[col].iloc[0], originales[col], places=2, msg=col)

    def test_companeros_tienen_dato_en_todos_los_pares(self):
        cfg = cargar_config()
        ruta = RAIZ / cfg["csv"]
        if not ruta.exists():
            self.skipTest(f"falta la copia de datos: {ruta}")
        df = leer_datos(ruta)
        cols = sorted({p[e] for p in cfg["par"] for e in ("x", "y")})
        out, _ = completar_p90(df[df["estado"] == "companero"], cols)
        self.assertEqual(len(out), 4)
        self.assertFalse(out[cols].isna().any().any())

    def test_config_real_coincide_con_el_csv(self):
        cfg = cargar_config()
        ruta = RAIZ / cfg["csv"]
        if not ruta.exists():
            self.skipTest(f"falta la copia de datos: {ruta}")
        df = leer_datos(ruta)
        validar_columnas(df, cfg["par"])
        self.assertEqual(len(cfg["par"]), 6)
        for par in cfg["par"]:
            self.assertTrue(par.get("x_ayuda") and par.get("y_ayuda"),
                            f"falta la explicación de algún eje en {par['clave']}")
            mejores = elegir_mejores(df, par, cfg["top_n"])
            self.assertEqual(len(mejores), cfg["top_n"])
            self.assertTrue((mejores["estado"] == "candidato").all())
            self.assertFalse(any(math.isnan(v) for v, _ in promedios(df, par).values()))


if __name__ == "__main__":
    unittest.main()
