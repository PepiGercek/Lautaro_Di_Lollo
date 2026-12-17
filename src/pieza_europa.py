"""Pieza "¿Quién reemplaza a Di Lollo?": sección "Alternativas en Europa".

Va entre la lista (03_ranking) y la selección. Uso (PowerShell, desde la carpeta del proyecto):
    .\\.venv\\Scripts\\python.exe .\\src\\pieza_europa.py

Lee config/pieza.toml (sección [europa]) y el CSV de data/origen/. Toma los centrales cuya
columna `league` (la liga de sus métricas) es una de las ligas europeas de la configuración y cuyo
estado es candidato, excluido_scouting o seguimiento. Genera en reports/pieza/:
  03b_europa_tabla.png       Tabla: puesto (rank, o rank_equivalente con * para excluidos y
                             seguimiento), nombre, club actual, liga, valor, minutos, pie, score y
                             nota. Di Lollo abajo como referencia.
  03b_europa_dispersion.png  Los mismos jugadores en un par de métricas por 90, con Di Lollo
                             (relleno blanco) como referencia y líneas de promedio del grupo.
  03b_europa.csv             Las filas de la tabla.
No recalcula ningún score: usa los valores del CSV tal como vienen.
"""

from __future__ import annotations

import argparse
import textwrap
import tomllib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from pieza_dispersiones import (  # noqa: E402
    AZUL_BOCA, CONFIG, FONDO, NOTA_LIGA, RAIZ, TINTA, TINTA_2, abreviar, cargar_config, dibujar,
    fecha_datos, fmt, leer_datos,
)
from pieza_ranking import GRIS_FILA, fmt_num, fmt_pie, fmt_valor  # noqa: E402

GRIS_PUNTO = "#9A9A9A"          # excluidos por scouting y seguimiento, en el scatter
ESTADOS_CON_ASTERISCO = ("excluido_scouting", "seguimiento")


# ---------------------------------------------------------------- datos

def filas_europa(df: pd.DataFrame, ligas: list[str], estados: list[str]) -> pd.DataFrame:
    """Centrales de ligas europeas con alguno de `estados`, ordenados por score (mayor primero).

    Agrega `puesto` ('22' para candidatos; '2*' con rank_equivalente para excluidos por
    scouting y seguimiento), `con_asterisco` y `otro_club` (club actual distinto del de las
    métricas). A igual score, el candidato va antes.
    """
    f = df[df["league"].isin(ligas) & df["estado"].isin(estados)].copy()
    f["con_asterisco"] = f["estado"].isin(ESTADOS_CON_ASTERISCO)
    numero = f["rank"].where(~f["con_asterisco"], f["rank_equivalente"])
    f["puesto"] = [("s/d" if pd.isna(n) else str(int(n))) + ("*" if a else "")
                   for n, a in zip(numero, f["con_asterisco"])]
    f["otro_club"] = f["stats_team"].notna() & (f["stats_team"] != f["current_team"])
    return f.sort_values(["score_adjusted", "con_asterisco"],
                         ascending=[False, True]).reset_index(drop=True)


def nota_fila(fila: pd.Series) -> str:
    """Columna `nota` del CSV (sin el '* ' inicial) y, si cambió de club, con qué club son las
    métricas."""
    partes = []
    if isinstance(fila.get("nota"), str) and fila["nota"].strip():
        partes.append(fila["nota"].strip().lstrip("*").strip())
    if fila.get("otro_club"):
        partes.append(f"métricas con {fila['stats_team']}")
    return "; ".join(partes)


def ligas_sin_jugadores(filas: pd.DataFrame, ligas: list[str]) -> list[str]:
    return [l for l in ligas if l not in set(filas["league"])]


def coeficientes(df: pd.DataFrame) -> dict[str, float]:
    """Coeficiente de cada liga, tal como viene en el CSV."""
    return df.dropna(subset=["league", "league_coefficient"]).groupby("league")[
        "league_coefficient"].first().to_dict()


def nota_coeficiente(df: pd.DataFrame, ligas: list[str]) -> list[str]:
    """Explicación del score: percentil en su liga × coeficiente de liga, con el ejemplo
    Serie A vs. Perú y los coeficientes de las ligas de la tabla."""
    coef = coeficientes(df)
    texto = ("SCORE: cada central se compara solo con los centrales de SU liga (score de 0 a 100) "
             "y después se multiplica por un coeficiente de liga: una escala propia, de Perú a la "
             "Premier, ordenada según el rating promedio de liga de Opta Power Rankings.")
    lineas = [texto]
    if "Serie A" in coef and "Peru Liga 1" in coef:
        a, p = coef["Serie A"], coef["Peru Liga 1"]
        lineas.append(f"Por eso un 60 en la Serie A no es lo mismo que un 60 en Perú: "
                      f"60 × {fmt(a)} = {fmt(round(60 * a, 1))} contra 60 × {fmt(p)} = "
                      f"{fmt(round(60 * p, 1))}.")
    presentes = sorted({l for l in ligas if l in coef}, key=lambda l: -coef[l])
    extra = [l for l in ("Argentina Liga Profesional", "Peru Liga 1") if l in coef]
    lineas.append("Coeficientes: " + " · ".join(f"{l} {coef[l]:.2f}".replace(".", ",")
                                                 for l in presentes + extra) + ".")
    return lineas


def _fuente(filas: pd.DataFrame) -> str:
    temporadas = ", ".join(sorted(filas["season_label"].dropna().astype(str).unique()))
    return (f"Datos: SofaScore · temporada {temporadas} · extracción {fecha_datos(filas)} · "
            "valor de mercado: estimación de SofaScore")


# ---------------------------------------------------------------- tabla

COLUMNAS = [  # (título, ancho en fracción de la figura, alineación)
    ("#", 0.04, "center"), ("Jugador", 0.14, "left"), ("Club actual", 0.15, "left"),
    ("Liga", 0.115, "left"), ("Valor", 0.06, "right"), ("Min", 0.045, "right"),
    ("Pie", 0.045, "center"), ("SCORE", 0.055, "right"), ("Nota", 0.31, "left"),
]
X0 = 0.02
X1 = X0 + sum(c[1] for c in COLUMNAS)
ANCHO_NOTA = 92                 # caracteres por línea en la columna Nota


def _x_columnas() -> list[tuple[float, str]]:
    xs, x = [], X0
    for _, ancho, al in COLUMNAS:
        xs.append((x + ancho / 2 if al == "center" else
                   (x + ancho - 0.006 if al == "right" else x), al))
        x += ancho
    return xs


def celdas(fila: pd.Series, es_ref: bool = False) -> list[str]:
    club = fila["current_team"] + (" †" if fila.get("otro_club") else "")
    return ["Ref." if es_ref else fila["puesto"], fila["name"], club, fila["league"],
            fmt_valor(fila.get("market_value")), fmt_num(fila.get("minutesPlayed"), 0),
            fmt_pie(fila.get("preferred_foot")), fmt_num(fila["score_adjusted"]),
            "referencia" if es_ref else nota_fila(fila)]


def dibujar_tabla(filas: pd.DataFrame, ref: pd.Series, ruta: Path, *, titulo_pieza: str,
                  subtitulo: str, notas: list[str], fuente: str) -> None:
    fig = plt.figure(figsize=(20, 13.5), dpi=100, facecolor=FONDO)
    alto_linea = 0.0155
    y_pie_top = 0.03 + alto_linea * len(notas)
    y_cab = 0.85
    alto = min(0.03, (y_cab - 0.012 - y_pie_top - 0.02) / (len(filas) + 1.6))

    fig.text(X0, 0.95, titulo_pieza, color=TINTA, fontsize=24, fontweight="bold")
    fig.text(X0, 0.937, subtitulo, color=TINTA_2, fontsize=14, va="top", linespacing=1.3)
    fig.add_artist(Rectangle((0.72, 0.915), 0.28, 0.06, transform=fig.transFigure,
                             color=TINTA, zorder=0))
    fig.text(0.98, 0.945, "EUROPA", color=FONDO, fontsize=24, fontweight="bold",
             ha="right", va="center")

    xcols = _x_columnas()
    for (titulo, _, _), (xa, al) in zip(COLUMNAS, xcols):
        fig.text(xa, y_cab, titulo, color=TINTA, fontsize=11, fontweight="bold",
                 ha=al, va="bottom")
    fig.add_artist(plt.Line2D([X0, X1], [y_cab - 0.006] * 2, transform=fig.transFigure,
                              color=TINTA, lw=1.4))

    def fila_en(y: float, fila: pd.Series, *, es_ref: bool = False) -> None:
        gris = not es_ref and bool(fila["con_asterisco"])
        if gris:
            fig.add_artist(Rectangle((X0, y - alto / 2), X1 - X0, alto,
                                     transform=fig.transFigure, color=GRIS_FILA, zorder=0))
        color = AZUL_BOCA if es_ref else (TINTA_2 if gris else TINTA)
        for i, (txt, (xa, al)) in enumerate(zip(celdas(fila, es_ref), xcols)):
            es_nota = i == len(COLUMNAS) - 1
            if es_nota:
                txt = "\n".join(textwrap.wrap(txt, ANCHO_NOTA)[:2])
            negrita = es_ref or COLUMNAS[i][0] == "SCORE" or (i == 1 and not gris)
            fig.text(xa, y, txt, color=color, ha=al, va="center", linespacing=1.0,
                     fontsize=(8.6 if "\n" in txt else 9.4) if es_nota else 10.5,
                     fontweight="bold" if negrita else "normal",
                     fontstyle="italic" if gris and i == 1 else "normal")

    y = y_cab - 0.012 - alto / 2
    for _, fila in filas.iterrows():
        fila_en(y, fila)
        y -= alto
    y -= alto * 0.3
    fig.add_artist(plt.Line2D([X0, X1], [y + alto * 0.15] * 2, transform=fig.transFigure,
                              color=TINTA_2, lw=0.8, ls="--"))
    y -= alto * 0.3
    fila_en(y, ref, es_ref=True)

    fig.text(X0, 0.012, fuente, color=TINTA_2, fontsize=9.5)
    for i, nota in enumerate(reversed(notas), start=1):
        fig.text(X0, 0.012 + alto_linea * i, nota, color=TINTA_2, fontsize=9.5)
    fig.text(X1, 0.015, "pepinalytics", color=AZUL_BOCA, fontsize=22, fontweight="bold",
             ha="right")

    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, facecolor=FONDO)
    plt.close(fig)


def exportar_csv(filas: pd.DataFrame, ref: pd.Series, ruta: Path) -> None:
    todo = pd.concat([filas, ref.to_frame().T.assign(puesto="Ref.", otro_club=False)])
    salida = pd.DataFrame({
        "puesto": todo["puesto"], "estado": todo["estado"], "jugador": todo["name"],
        "club_actual": todo["current_team"], "club_metricas": todo["stats_team"],
        "liga": todo["league"], "valor_eur": todo["market_value"],
        "minutos_liga": todo["minutesPlayed"], "pie": todo["preferred_foot"],
        "score_en_su_liga": todo["score_0_100"], "coef_liga": todo["league_coefficient"],
        "score": todo["score_adjusted"],
        "nota": [nota_fila(f) for _, f in todo.iterrows()],
    })
    ruta.parent.mkdir(parents=True, exist_ok=True)
    salida.to_csv(ruta, index=False, encoding="utf-8-sig")


# ---------------------------------------------------------------- pieza

def generar(df: pd.DataFrame, cfg: dict, salida: Path) -> tuple[Path, Path, Path]:
    eu = cfg["europa"]
    faltan = [c for c in (eu["x"], eu["y"], "stats_team", "rank_equivalente")
              if c not in df.columns]
    if faltan:
        raise KeyError(f"Columnas que no están en el CSV: {', '.join(faltan)}")
    filas = filas_europa(df, eu["ligas"], eu["estados"])
    if filas.empty:
        raise ValueError("Ningún jugador de las ligas europeas de [europa] en el CSV.")
    ref = df[df["estado"] == "referencia"].iloc[0].copy()
    ref["puesto"], ref["con_asterisco"], ref["otro_club"] = "Ref.", False, False

    n_cand = int((~filas["con_asterisco"]).sum())
    conteo = filas["estado"].value_counts()
    sin = ligas_sin_jugadores(filas, eu["ligas"])
    minimo = cfg["minutos_minimos"]
    pocos = filas[filas["minutesPlayed"] < minimo]

    # ---- tabla
    notas_tabla = nota_coeficiente(df, eu["ligas"]) + [
        "* Excluido por criterio de scouting (motivo en la nota) o en seguimiento: no está en "
        "el ranking; el número es el puesto que tendría por su score. Filas en gris.",
        "† El club actual no es el de las métricas: la liga es la de las métricas (dice con qué "
        "club en la nota).",
        NOTA_LIGA,
    ]
    if sin:
        notas_tabla.append("Sin jugadores en el CSV de: " + ", ".join(sin) + ".")
    partes = [f"{n_cand} candidatos"]
    if conteo.get("excluido_scouting"):
        partes.append(f"{conteo['excluido_scouting']} excluidos por scouting")
    if conteo.get("seguimiento"):
        partes.append(f"{conteo['seguimiento']} en seguimiento")
    subtitulo = (f"{eu['titulo']}: centrales de ligas europeas, por score\n"
                 + ", ".join(partes) + " · Di Lollo como referencia")
    png_tabla = salida / "03b_europa_tabla.png"
    dibujar_tabla(filas, ref, png_tabla, titulo_pieza=cfg["titulo_pieza"],
                  subtitulo=subtitulo, notas=notas_tabla,
                  fuente=_fuente(pd.concat([filas, ref.to_frame().T])))
    csv = salida / "03b_europa.csv"
    exportar_csv(filas, ref, csv)

    # ---- dispersión
    par = {"clave": "europa", "titulo": eu["titulo"], "invertir_x": False,
           **{k: eu[k] for k in ("x", "x_label", "x_ayuda", "y", "y_label", "y_ayuda")}}
    con_dato = filas.dropna(subset=[par["x"], par["y"]])
    sin_dato = filas[~filas.index.isin(con_dato.index)]
    prom = {e: (con_dato[par[e]].mean(), len(con_dato)) for e in ("x", "y")}
    notas_disp = [
        NOTA_LIGA,
        "Valores por 90 tal como vienen en el CSV, cada uno en su liga (Di Lollo, en la LPF). "
        "Ligas de distinto nivel: comparar con cautela.",
        f"* En gris: excluidos por scouting o en seguimiento. Líneas de promedio: media de los "
        f"{len(con_dato)} jugadores europeos del gráfico, sin Di Lollo.",
    ]
    if len(pocos):
        notas_disp.append(f"Menos de {minimo} min en su liga (muestra chica): "
                          + ", ".join(f"{abreviar(f['name'])} {int(f['minutesPlayed'])}"
                                      for _, f in pocos.iterrows()) + ".")
    if len(sin_dato):
        notas_disp.append("Sin dato en este par: " + ", ".join(abreviar(n)
                                                                for n in sin_dato["name"]))
    asterisco = con_dato[con_dato["con_asterisco"]]["name"]
    png_disp = salida / "03b_europa_dispersion.png"
    dibujar(pd.concat([ref.to_frame().T, con_dato]), par, png_disp,
            titulo_pieza=cfg["titulo_pieza"],
            subtitulo=f"{eu['titulo']}: Di Lollo vs. los {len(con_dato)} centrales de ligas "
                      "europeas",
            notas=notas_disp, fuente=_fuente(con_dato), prom=prom,
            marcas={n: "*" for n in asterisco}, colores={n: GRIS_PUNTO for n in asterisco},
            ref_estilo={"relleno": "white", "borde": TINTA, "texto": TINTA},
            titulo_faja="Europa")
    return png_tabla, png_disp, csv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--config", type=Path, default=CONFIG)
    args = parser.parse_args(argv)
    try:
        cfg = cargar_config(args.config)
        df = leer_datos(RAIZ / cfg["csv"])
        rutas = generar(df, cfg, RAIZ / cfg["salida"])
    except (OSError, ValueError, KeyError, tomllib.TOMLDecodeError) as error:
        parser.error(str(error))
    for r in rutas:
        print(f"Listo: {r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
