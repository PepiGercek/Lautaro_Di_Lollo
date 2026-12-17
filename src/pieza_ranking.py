"""Pieza "¿Quién reemplaza a Di Lollo?", parte 3: la tabla del ranking.

Uso (PowerShell, desde la carpeta del proyecto):
    .\\.venv\\Scripts\\python.exe .\\src\\pieza_ranking.py

Lee config/pieza.toml (sección [ranking]), el CSV de data/origen/ y la configuración del rol
(data/origen/central_para_boca.yaml) para tomar las métricas, categorías y pesos del score.
Genera:
  reports/pieza/03_ranking.png  Tabla: los `top` primeros candidatos, los excluidos por scouting
                                que caerían en ese rango (en gris, con su puesto equivalente y *),
                                y Di Lollo como referencia. Muestra la cuenta del score
                                (score en su liga × coeficiente de liga = score) y un mapa con los
                                14 percentiles de cada jugador, agrupados por categoría y con su peso.
  reports/pieza/03_ranking.csv  Las mismas filas, para tener a mano al elegir.
No recalcula ningún score: usa los valores del CSV tal como vienen.
"""

from __future__ import annotations

import argparse
import re
import string
import tomllib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from pieza_dispersiones import (  # noqa: E402
    AZUL_BOCA, CONFIG, FONDO, NOTA_LIGA, RAIZ, TINTA, TINTA_2, abreviar, cargar_config,
    fecha_datos, leer_datos,
)
from seleccion import filas_con_decision, leer_seleccion, validar_seleccion  # noqa: E402

GRIS_FILA = "#DEDEDA"       # fondo de las filas de excluidos
ESCALA = LinearSegmentedColormap.from_list("percentil", ["#F7F8FB", AZUL_BOCA])

LIGAS_CORTAS = {
    "Argentina Liga Profesional": "Argentina", "Brasileirão Série A": "Brasil",
    "Mexico LigaMX Apertura": "México", "Mexico LigaMX Clausura": "México",
    "Colombia Primera A Apertura": "Colombia", "Ecuador LigaPro": "Ecuador",
    "Uruguay Primera Division": "Uruguay", "Chile Primera Division": "Chile",
    "Peru Liga 1": "Perú", "MLS": "MLS", "Serie A": "Italia", "La Liga": "España",
    "Premier League": "Inglaterra", "Bundesliga": "Alemania", "Liga Portugal": "Portugal",
    "Eredivisie": "Países Bajos", "Belgian Pro League": "Bélgica",
}

# Rótulos cortos para el encabezado del mapa (clave = columna pct_ sin el prefijo).
ROTULOS_CORTOS = {
    "aerialDuelsWon_p90": "Aéreos gan./90", "aerialDuelsWonPercentage": "Aéreos gan. %",
    "clearances_p90": "Despejes/90", "interceptions_p90": "Intercep./90",
    "blockedShots_p90": "Bloqueos/90", "tackles_p90": "Entradas/90",
    "groundDuelsWonPercentage": "Duelos piso %", "dribbledPast_p90": "Regateado/90 ↓",
    "accurateLongBalls_p90": "Largos prec./90", "accurateLongBallsPercentage": "Largos prec. %",
    "accuratePassesPercentage": "Pases prec. %",
    "accurateFinalThirdPasses_p90": "Últ. tercio/90",
    "errorLeadToShot+errorLeadToGoal_p90": "Errores/90 ↓", "goals_p90": "Goles/90",
}


# ---------------------------------------------------------------- datos

_METRICA = re.compile(
    r"-\s*\{label:\s*(?P<label>[^,]+),\s*category:\s*(?P<cat>[^,]+),\s*"
    r"(?:column:\s*(?P<col>\w+)|columns:\s*\[(?P<cols>[^\]]+)\]),\s*"
    r"per90:\s*(?P<p90>true|false),\s*weight:\s*(?P<peso>\d+)(?P<inv>,\s*invert:\s*true)?\s*\}")


def leer_metricas_rol(ruta: Path) -> list[dict]:
    """Métricas del score (etiqueta, categoría, peso, columna pct_) desde el YAML del rol.

    Lee solo las líneas `- {label: ..., weight: N}` de la sección metrics; no hace falta PyYAML.
    """
    metricas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        m = _METRICA.search(linea)
        if not m:
            continue
        base = m["col"] or "+".join(c.strip() for c in m["cols"].split(","))
        clave = base + ("_p90" if m["p90"] == "true" else "")
        metricas.append({"label": m["label"].strip(), "categoria": m["cat"].strip(),
                         "peso": int(m["peso"]), "invertida": bool(m["inv"]),
                         "clave": clave, "pct": f"pct_{clave}"})
    if not metricas:
        raise ValueError(f"No encontré métricas en {ruta}")
    return metricas


def filas_ranking(df: pd.DataFrame, top: int, incluir_excluidos: bool = True) -> pd.DataFrame:
    """Candidatos con rank <= top y, si corresponde, excluidos con rank_equivalente <= top.

    Ordenados por score_adjusted (mayor primero); a igual score, el candidato va antes.
    Agrega `puesto` (texto: '3' o '2*') y `es_excluido`.
    """
    cand = df[(df["estado"] == "candidato") & (df["rank"] <= top)].copy()
    cand["es_excluido"] = False
    cand["puesto"] = cand["rank"].astype(int).astype(str)
    partes = [cand]
    if incluir_excluidos:
        exc = df[(df["estado"] == "excluido_scouting")
                 & (df["rank_equivalente"] <= top)].copy()
        exc["es_excluido"] = True
        exc["puesto"] = exc["rank_equivalente"].astype(int).astype(str) + "*"
        partes.append(exc)
    filas = pd.concat(partes)
    return filas.sort_values(["score_adjusted", "es_excluido"],
                             ascending=[False, True]).reset_index(drop=True)


def superados_por(df: pd.DataFrame, score: float) -> int:
    """Cuántos candidatos tienen un score mayor que `score`."""
    c = df[df["estado"] == "candidato"]
    return int((c["score_adjusted"] > score).sum())


def notas_de(fila: pd.Series) -> list[str]:
    """Notas del CSV para una fila: `nota` (sin el '* ' inicial) y cada aviso de review_flags."""
    notas = []
    if isinstance(fila.get("nota"), str) and fila["nota"].strip():
        notas.append(fila["nota"].strip().lstrip("*").strip())
    if isinstance(fila.get("review_flags"), str):
        notas += [n.strip() for n in fila["review_flags"].split(";") if n.strip()]
    return notas


def asignar_letras(filas: pd.DataFrame) -> tuple[list[str], dict[str, str]]:
    """Una letra por nota distinta, en orden de aparición. Devuelve letras por fila y el índice."""
    indice: dict[str, str] = {}
    por_fila = []
    for _, fila in filas.iterrows():
        letras = []
        for nota in notas_de(fila):
            if nota not in indice:
                indice[nota] = string.ascii_lowercase[len(indice) % 26]
            letras.append(indice[nota])
        por_fila.append(",".join(dict.fromkeys(letras)))
    return por_fila, indice


# ---------------------------------------------------------------- formato

def fmt_num(v, dec: int = 1) -> str:
    return "–" if pd.isna(v) else f"{v:.{dec}f}".replace(".", ",")


def fmt_valor(v) -> str:
    if pd.isna(v):
        return "s/d"
    return f"{fmt_num(v / 1e6)} M€" if v >= 1e6 else f"{int(round(v / 1e3))} mil €"


def fmt_contrato(v) -> str:
    if not isinstance(v, str) or len(v) < 7:
        return "s/d"
    return f"{v[5:7]}/{v[:4]}"


def fmt_pie(v) -> str:
    return {"Right": "Der.", "Left": "Izq.", "Both": "Ambos"}.get(v, "s/d")


def fmt_nac(v) -> str:
    return v.replace(",", "/") if isinstance(v, str) else "s/d"


def liga_corta(v) -> str:
    return LIGAS_CORTAS.get(v, v) if isinstance(v, str) else "s/d"


def fmt_edad(v) -> str:
    return "s/d" if pd.isna(v) else str(int(v))


# ---------------------------------------------------------------- tabla

COLUMNAS = [  # (título, ancho en fracción de la figura, alineación)
    ("#", 0.032, "center"), ("Jugador", 0.128, "left"), ("Notas", 0.034, "center"),
    ("Club", 0.112, "left"), ("Liga", 0.062, "left"), ("Edad", 0.03, "center"),
    ("Nac.", 0.05, "center"), ("Pie", 0.03, "center"), ("Valor", 0.05, "right"),
    ("Contrato", 0.048, "center"), ("Min", 0.036, "right"),
    ("Score\nen su liga", 0.048, "right"), ("× Coef.\nliga", 0.04, "right"),
    ("= SCORE", 0.048, "right"),
]
X0 = 0.018
X_MAPA0, X_MAPA1 = 0.80, 0.985
HUECO_CAT = 0.004


def _celdas_fila(fila: pd.Series, letras: str, es_ref: bool) -> list[str]:
    return [
        "Ref." if es_ref else fila["puesto"], fila["name"], letras, fila["current_team"],
        liga_corta(fila["league"]), fmt_edad(fila.get("age_completed")),
        fmt_nac(fila.get("all_nationalities")), fmt_pie(fila.get("preferred_foot")),
        fmt_valor(fila.get("market_value")), fmt_contrato(fila.get("contract_until")),
        fmt_num(fila.get("minutesPlayed"), 0), fmt_num(fila["score_0_100"]),
        fmt_num(fila["league_coefficient"], 2), fmt_num(fila["score_adjusted"]),
    ]


def _x_columnas() -> list[tuple[float, float, str]]:
    """(x de anclaje, ancho, alineación) por columna."""
    xs, x = [], X0
    for _, ancho, al in COLUMNAS:
        ancla = x + ancho / 2 if al == "center" else (x + ancho - 0.004 if al == "right" else x)
        xs.append((ancla, ancho, al))
        x += ancho
    return xs


def _x_mapa(metricas: list[dict]) -> list[tuple[float, float]]:
    """(x inicial, ancho) de cada celda del mapa, con un hueco entre categorías."""
    cambios = sum(1 for a, b in zip(metricas, metricas[1:]) if a["categoria"] != b["categoria"])
    ancho = (X_MAPA1 - X_MAPA0 - cambios * HUECO_CAT) / len(metricas)
    xs, x = [], X_MAPA0
    for i, m in enumerate(metricas):
        if i and m["categoria"] != metricas[i - 1]["categoria"]:
            x += HUECO_CAT
        xs.append((x, ancho))
        x += ancho
    return xs


def dibujar_tabla(filas: pd.DataFrame, ref: pd.Series, metricas: list[dict], ruta: Path, *,
                  titulo_pieza: str, subtitulo: str, notas: list[str], fuente: str,
                  menciones: pd.DataFrame | None = None) -> None:
    """Tabla del ranking. Debajo de la línea punteada van Di Lollo y las menciones del autor."""
    menciones = menciones if menciones is not None else pd.DataFrame()
    letras, indice = asignar_letras(pd.concat([filas, ref.to_frame().T, menciones]))
    letras_filas = letras[:len(filas)]
    letra_ref = letras[len(filas)]
    letras_menc = letras[len(filas) + 1:]
    notas_letras = [f"({l}) {n}" for n, l in indice.items()]
    pie = notas + notas_letras

    fig = plt.figure(figsize=(22, 14), dpi=100, facecolor=FONDO)
    alto_linea = 0.0145
    y_pie_top = 0.03 + alto_linea * len(pie)
    y_cab = 0.80                                  # base del encabezado de columnas
    n = len(filas) + 1.6 + len(menciones)         # filas + separación + referencia + menciones
    alto = min(0.027, (y_cab - 0.012 - y_pie_top - 0.02) / n)

    # Título.
    fig.text(X0, 0.955, titulo_pieza, color=TINTA, fontsize=24, fontweight="bold")
    fig.text(X0, 0.925, subtitulo, color=TINTA_2, fontsize=14)

    # Encabezado de columnas.
    xcols = _x_columnas()
    for (titulo, _, _), (xa, _, al) in zip(COLUMNAS, xcols):
        fig.text(xa, y_cab, titulo, color=TINTA, fontsize=10, fontweight="bold",
                 ha=al, va="bottom", linespacing=1.1)
    # Encabezado del mapa: categoría arriba, métrica (rotada) con su peso.
    xmapa = _x_mapa(metricas)
    for (x, ancho), m in zip(xmapa, metricas):
        rot = ROTULOS_CORTOS.get(m["clave"], m["label"])
        fig.text(x + ancho / 2, y_cab, f"{rot} ×{m['peso']}", color=TINTA, fontsize=9,
                 rotation=90, ha="center", va="bottom")
    cats: dict[str, list[float]] = {}
    for (x, ancho), m in zip(xmapa, metricas):
        cats.setdefault(m["categoria"], []).extend([x, x + ancho])
    for cat, xs in cats.items():
        x_a, x_b = min(xs), max(xs)
        del_grupo = [m for m in metricas if m["categoria"] == cat]
        peso = sum(m["peso"] for m in del_grupo)
        nombre = cat.replace(" ", "\n", 1) if len(del_grupo) <= 2 else cat  # grupos angostos
        fig.add_artist(plt.Line2D([x_a, x_b], [0.905, 0.905], transform=fig.transFigure,
                                  color=TINTA, lw=1.2))
        # Las categorías de una sola columna (Errores, Gol) van más chicas para no pegarse.
        fig.text((x_a + x_b) / 2, 0.909, f"{nombre}\n({peso})", color=TINTA,
                 fontsize=7.4 if len(del_grupo) == 1 else 8.6,
                 ha="center", va="bottom", fontweight="bold", linespacing=1.05)
    fig.text((X_MAPA0 + X_MAPA1) / 2, 0.952, "Percentil en su liga por métrica (peso)",
             color=TINTA_2, fontsize=10, ha="center")
    fig.add_artist(plt.Line2D([X0, X_MAPA1], [y_cab - 0.006] * 2, transform=fig.transFigure,
                              color=TINTA, lw=1.4))

    def fila_en(y: float, fila: pd.Series, letras_f: str, *, es_ref=False, excluido=False):
        if excluido:
            fig.add_artist(Rectangle((X0, y - alto / 2), X_MAPA1 - X0, alto,
                                     transform=fig.transFigure, color=GRIS_FILA, zorder=0))
        color = AZUL_BOCA if es_ref else (TINTA_2 if excluido else TINTA)
        for i, (txt, (xa, _, al)) in enumerate(zip(_celdas_fila(fila, letras_f, es_ref), xcols)):
            negrita = es_ref or i == len(COLUMNAS) - 1 or (i == 1 and not excluido)
            fig.text(xa, y, txt, color=color, fontsize=10.5, ha=al, va="center",
                     fontweight="bold" if negrita else "normal",
                     fontstyle="italic" if excluido and i == 1 else "normal")
        for (x, ancho), m in zip(xmapa, metricas):
            v = fila.get(m["pct"])
            if pd.isna(v):
                fig.add_artist(Rectangle((x, y - alto / 2 + 0.001), ancho, alto - 0.002,
                                         transform=fig.transFigure, facecolor=FONDO,
                                         edgecolor=TINTA_2, lw=0.4))
                fig.text(x + ancho / 2, y, "–", color=TINTA_2, fontsize=8, ha="center",
                         va="center")
                continue
            fig.add_artist(Rectangle((x, y - alto / 2 + 0.001), ancho, alto - 0.002,
                                     transform=fig.transFigure, color=ESCALA(v / 100)))
            texto_v = f"{v:.0f}"
            fig.text(x + ancho / 2, y, texto_v, fontsize=7 if len(texto_v) == 3 else 8,
                     ha="center", va="center",
                     color="white" if v >= 55 else TINTA)

    y = y_cab - 0.012 - alto / 2
    for (_, fila), l in zip(filas.iterrows(), letras_filas):
        fila_en(y, fila, l, excluido=bool(fila["es_excluido"]))
        y -= alto
    y -= alto * 0.3
    fig.add_artist(plt.Line2D([X0, X_MAPA1], [y + alto * 0.15] * 2, transform=fig.transFigure,
                              color=TINTA_2, lw=0.8, ls="--"))
    y -= alto * 0.3
    fila_en(y, ref, letra_ref, es_ref=True)
    for (_, fila), l in zip(menciones.iterrows(), letras_menc):
        y -= alto
        fila_en(y, fila, l)

    # Pie.
    fig.text(X0, 0.012, fuente, color=TINTA_2, fontsize=9.5)
    for i, nota in enumerate(reversed(pie), start=1):
        fig.text(X0, 0.012 + alto_linea * i, nota, color=TINTA_2, fontsize=9.5)
    fig.text(X_MAPA1, 0.015, "pepinalytics", color=AZUL_BOCA, fontsize=22,
             fontweight="bold", ha="right")

    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, facecolor=FONDO)
    plt.close(fig)


def exportar_csv(filas: pd.DataFrame, ref: pd.Series, ruta: Path,
                 menciones: pd.DataFrame | None = None) -> None:
    todo = pd.concat([filas, ref.to_frame().T.assign(puesto="Ref.", es_excluido=False),
                      menciones if menciones is not None else pd.DataFrame()])
    salida = pd.DataFrame({
        "puesto": todo["puesto"], "estado": todo["estado"], "jugador": todo["name"],
        "club": todo["current_team"], "liga": todo["league"], "edad": todo["age_completed"],
        "nacionalidad": todo["all_nationalities"], "pie": todo["preferred_foot"],
        "valor_eur": todo["market_value"], "contrato": todo["contract_until"],
        "minutos_liga": todo["minutesPlayed"], "score_en_su_liga": todo["score_0_100"],
        "coef_liga": todo["league_coefficient"], "score": todo["score_adjusted"],
        "notas": [" | ".join(notas_de(f)) for _, f in todo.iterrows()],
    })
    ruta.parent.mkdir(parents=True, exist_ok=True)
    salida.to_csv(ruta, index=False, encoding="utf-8-sig")


# ---------------------------------------------------------------- pieza

def generar(df: pd.DataFrame, cfg: dict, salida: Path) -> tuple[Path, Path]:
    rk = cfg["ranking"]
    metricas = leer_metricas_rol(RAIZ / rk["rol"])
    faltan = [m["pct"] for m in metricas if m["pct"] not in df.columns]
    if faltan:
        raise KeyError(f"Columnas de percentil que no están en el CSV: {', '.join(faltan)}")
    filas = filas_ranking(df, rk["top"], rk.get("incluir_excluidos", True))
    ref = df[df["estado"] == "referencia"].iloc[0].copy()
    ref["puesto"], ref["es_excluido"] = "Ref.", False

    # Menciones del autor (decision = "mencion" en seleccion.toml): filas debajo de Di Lollo.
    menciones = pd.DataFrame()
    ruta_sel = RAIZ / rk.get("seleccion", "config/seleccion.toml")
    if ruta_sel.exists():
        sel = leer_seleccion(ruta_sel)
        for aviso in validar_seleccion(sel, df):
            print(f"Aviso: {aviso}")
        menciones = filas_con_decision(sel, df, "mencion")
        if len(menciones):
            menciones["es_excluido"] = False
            menciones["nota"] = "mención del autor: " + menciones["justificacion"]

    cand = df[df["estado"] == "candidato"]
    sin_score = cand[cand["score_adjusted"].isna()]
    peso_total = sum(m["peso"] for m in metricas)
    arriba = superados_por(df, ref["score_adjusted"])
    notas = [
        f"SCORE = percentil del jugador entre los centrales de su liga (0-100, sobre el promedio "
        f"ponderado de los z-scores de {len(metricas)} métricas; pesos en el encabezado, suman "
        f"{peso_total}) × coeficiente de la liga.",
        "Colores: percentil de cada métrica dentro de su liga (más oscuro = mejor). En las "
        "marcadas con ↓ menos es mejor y el percentil ya está dado vuelta. Es una guía visual: "
        "el score usa z-scores, no percentiles.",
        f"* Excluido por criterio de scouting: no está en el ranking; el número es el puesto que "
        f"tendría por su score. Di Lollo (referencia): {arriba} candidatos tienen más score.",
        f"{len(cand) - len(sin_score)} candidatos con score. "
        + (f"{len(sin_score)} quedaron sin score por datos insuficientes "
           f"({', '.join(sorted(sin_score['league'].dropna().unique()))}) y no figuran."
           if len(sin_score) else ""),
        NOTA_LIGA,
    ]
    todos = pd.concat([filas, ref.to_frame().T, menciones])
    temporadas = ", ".join(sorted(todos["season_label"].dropna().astype(str).unique()))
    fuente = (f"Datos: SofaScore · temporada {temporadas} · extracción {fecha_datos(todos)} · "
              "valor de mercado: estimación de SofaScore")
    n_exc = int(filas["es_excluido"].sum())
    subtitulo = (f"La lista: los {rk['top']} primeros candidatos por score"
                 + (f", con {n_exc} excluidos por scouting intercalados en gris" if n_exc else "")
                 + ", y Di Lollo como referencia"
                 + (" (debajo, " + " y ".join(abreviar(n) for n in menciones["name"])
                    + ", mención del autor)" if len(menciones) else ""))
    png, csv = salida / "03_ranking.png", salida / "03_ranking.csv"
    dibujar_tabla(filas, ref, metricas, png, titulo_pieza=cfg["titulo_pieza"],
                  subtitulo=subtitulo, notas=notas, fuente=fuente, menciones=menciones)
    exportar_csv(filas, ref, csv, menciones)
    return png, csv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--config", type=Path, default=CONFIG)
    args = parser.parse_args(argv)
    try:
        cfg = cargar_config(args.config)
        df = leer_datos(RAIZ / cfg["csv"])
        png, csv = generar(df, cfg, RAIZ / cfg["salida"])
    except (OSError, ValueError, KeyError, tomllib.TOMLDecodeError) as error:
        parser.error(str(error))
    print(f"Tabla: {png}\nCSV:   {csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
