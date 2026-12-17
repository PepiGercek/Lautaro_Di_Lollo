"""Pieza "¿Quién reemplaza a Di Lollo?": gráficos de dispersión.

Uso (PowerShell, desde la carpeta del proyecto):
    .\\.venv\\Scripts\\python.exe .\\src\\pieza_dispersiones.py

Lee config/pieza.toml y el CSV de data/origen/ (copia del proyecto de scouting) y genera en
reports/pieza/, por cada par de métricas:
  01_companeros_<clave>.png  Di Lollo vs. los otros centrales de Boca (estado = companero).
  02_dispersion_<clave>.png  Di Lollo vs. los N mejores candidatos en ese par.

"Mejores en el par" = mayor promedio de los dos percentiles pct_<métrica> del CSV (cada percentil
está calculado dentro de la liga del jugador). Las líneas de promedio usan todos los candidatos
(estado = candidato) con dato en esa métrica. Los valores graficados son los reales (por 90 o %).
Las métricas son de la liga local de cada jugador: no incluyen torneos internacionales ni copas.
"""

from __future__ import annotations

import argparse
import math
import os
import tomllib
from dataclasses import dataclass, replace
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path

import matplotlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, PngImagePlugin

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
CONFIG = RAIZ / "config" / "pieza.toml"

# Estilo claro, de punto y nombre, con Di Lollo destacado con los colores de Boca.
FONDO = "#EEEEEC"
TINTA = "#1A1A1A"
TINTA_2 = "#5E5E5E"
LINEA_PROMEDIO = "#8A8A8A"
AZUL_BOCA = "#103F8C"
ORO_BOCA = "#F2B300"

# Tamaño de los puntos (área en puntos², como `s` de scatter) y borde.
TAM_PUNTO, BORDE_PUNTO = 34, 1
TAM_REF, BORDE_REF = 260, 3

# Posiciones de prueba para el nombre: dirección (x, y), alineación y distancia extra en puntos.
# La distancia base es el radio del punto + 3 pt, así el nombre nunca tapa su propio punto.
_DIRECCIONES = [
    (0, -1, "center", "top"), (0, 1, "center", "bottom"),
    (1, 0, "left", "center"), (-1, 0, "right", "center"),
    (1, -1, "left", "top"), (-1, -1, "right", "top"),
    (1, 1, "left", "bottom"), (-1, 1, "right", "bottom"),
]
POSICIONES = [(*d, extra) for extra in (0, 7, 14) for d in _DIRECCIONES]


# ---------------------------------------------------------------- datos

def cargar_config(ruta: Path = CONFIG) -> dict:
    with ruta.open("rb") as archivo:
        cfg = tomllib.load(archivo)
    for par in cfg["par"]:
        par.setdefault("invertir_x", False)
    return cfg


def leer_datos(ruta: Path) -> pd.DataFrame:
    return pd.read_csv(ruta, encoding="utf-8-sig")


def validar_columnas(df: pd.DataFrame, pares: list[dict]) -> None:
    faltan = sorted({c for p in pares for eje in ("x", "y")
                     for c in (p[eje], f"pct_{p[eje]}") if c not in df.columns})
    if faltan:
        raise KeyError(f"Columnas que no están en el CSV: {', '.join(faltan)}")
    if (df["estado"] == "referencia").sum() != 1:
        raise ValueError("El CSV debe tener exactamente una fila con estado = referencia.")


def candidatos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["estado"] == "candidato"]


def elegir_mejores(df: pd.DataFrame, par: dict, n: int) -> pd.DataFrame:
    """Los n candidatos con mayor promedio de percentiles en las dos métricas del par.

    Sin dato en alguna de las cuatro columnas, el jugador no entra (no se rellena con 0).
    Empates: decide el puesto del ranking general (rank).
    """
    cols = [par["x"], par["y"], f"pct_{par['x']}", f"pct_{par['y']}"]
    c = candidatos(df).dropna(subset=cols).copy()
    c["orden_par"] = (c[f"pct_{par['x']}"] + c[f"pct_{par['y']}"]) / 2
    return c.sort_values(["orden_par", "rank"], ascending=[False, True]).head(n)


def promedios(df: pd.DataFrame, par: dict) -> dict:
    """Media de cada eje sobre todos los candidatos con dato, y cuántos son."""
    c = candidatos(df)
    return {eje: (c[par[eje]].mean(), int(c[par[eje]].notna().sum())) for eje in ("x", "y")}


def abreviar(nombre: str) -> str:
    """'Francisco Álvarez' -> 'F. Álvarez'; 'Lautaro Di Lollo' -> 'L. Di Lollo'."""
    partes = nombre.split()
    return nombre if len(partes) < 2 else f"{partes[0][0]}. {' '.join(partes[1:])}"


def fmt(v: float) -> str:
    return f"{v:g}".replace(".", ",")


def fecha_datos(df: pd.DataFrame) -> str:
    """Fecha de extracción, o el rango si los jugadores se extrajeron en días distintos."""
    fechas = pd.to_datetime(df["stats_extracted_at_utc"], utc=True, errors="coerce").dropna()
    if not len(fechas):
        return "sin fecha"
    desde, hasta = (f.strftime("%d/%m/%Y") for f in (fechas.min(), fechas.max()))
    return desde if desde == hasta else f"{desde} a {hasta}"


def completar_p90(df: pd.DataFrame, columnas: list[str],
                  estados: tuple[str, ...] = ("companero",)) -> tuple[pd.DataFrame, list[str]]:
    """Completa columnas <total>_p90 vacías como total ÷ minutos × 90 (fórmula del origen).

    Solo en las filas de `estados` (por defecto, los compañeros: el CSV trae sus totales pero no
    sus valores por 90). No toca a los candidatos. Devuelve la tabla y los nombres completados.
    """
    df = df.copy()
    completados: set[str] = set()
    filas = df["estado"].isin(estados) & (df["minutesPlayed"] > 0)
    for col in columnas:
        total = col.removesuffix("_p90")
        if not col.endswith("_p90") or total not in df.columns:
            continue
        vacias = filas & df[col].isna() & df[total].notna()
        df.loc[vacias, col] = df.loc[vacias, total] / df.loc[vacias, "minutesPlayed"] * 90
        completados.update(df.loc[vacias, "name"])
    return df, [n for n in df["name"] if n in completados]


# ---------------------------------------------------------------- gráfico

def radio_pt(tam: float, borde: float) -> float:
    """Radio del punto en puntos tipográficos (s de scatter es el área en puntos²)."""
    return tam ** 0.5 / 2 + borde / 2


def _colocar(texto, direccion: tuple, radio: float) -> None:
    dx, dy, ha, va, extra = direccion
    dist = radio + 3 + extra
    factor = 0.75 if dx and dy else 1  # las diagonales, un poco más cerca
    texto.set_position((dx * dist * factor, dy * dist * factor))
    texto.set_ha(ha)
    texto.set_va(va)


def _ubicar_nombres(fig, ax, rotulos) -> None:
    """Ubica cada nombre donde no pise otros nombres ni puntos (con su tamaño real).

    `rotulos` es una lista de (xy, texto, radio en pt). Se prueba cada posición de POSICIONES;
    si ninguna queda libre, se usa la que menos choques tiene.
    """
    fig.canvas.draw()
    render = fig.canvas.get_renderer()
    marco = ax.get_window_extent(render)
    px_por_pt = fig.dpi / 72
    puntos = []
    for xy, _, radio in rotulos:
        px, py = ax.transData.transform(xy)
        r = radio * px_por_pt
        puntos.append(Bbox.from_extents(px - r, py - r, px + r, py + r))
    # Reservar el texto de los rótulos con guía, sin incluir el rectángulo
    # completo de la flecha, que bloquearía el espacio entre puntos vecinos.
    ocupadas = [Text.get_window_extent(t, render).expanded(1.03, 1.08)
                for _, t, _ in rotulos if t.arrow_patch is not None]
    if ocupadas:
        ocupadas.extend(linea.get_window_extent(render).padded(1) for linea in ax.lines)
    for i, (_, texto, radio) in enumerate(rotulos):
        if texto.arrow_patch is not None:
            continue
        mejor, menor = None, None
        for direccion in POSICIONES:
            _colocar(texto, direccion, radio)
            caja = texto.get_window_extent(render).expanded(1.03, 1.08)
            dentro = marco.contains(caja.x0, caja.y0) and marco.contains(caja.x1, caja.y1)
            choques = (sum(caja.overlaps(o) for o in ocupadas)
                       + sum(caja.overlaps(p) for j, p in enumerate(puntos) if j != i)
                       + (0 if dentro else 100))
            if menor is None or choques < menor:
                mejor, menor = (direccion, caja), choques
            if choques == 0:
                break
        _colocar(texto, mejor[0], radio)
        ocupadas.append(mejor[1])


def _limites(valores: list[float]) -> tuple[float, float]:
    lo, hi = min(valores), max(valores)
    margen = (hi - lo) * 0.07 or abs(hi) * 0.1 or 1
    return lo - margen, hi + margen


def dibujar(puntos: pd.DataFrame, par: dict, ruta: Path, *, titulo_pieza: str,
            subtitulo: str, notas: list[str], fuente: str, prom: dict | None = None,
            marcas: dict[str, str] | None = None, colores: dict[str, str] | None = None,
            ref_estilo: dict | None = None, titulo_faja: str | None = None,
            desplazamientos: dict[str, tuple[int, int, str]] | None = None) -> None:
    """Un punto y un nombre por jugador; la referencia (Di Lollo) destacada.

    Versión apaisada que usa pieza_europa.py. Opciones de estilo:
      colores     nombre -> color del punto y del nombre (por defecto, TINTA).
      ref_estilo  relleno, borde y color del nombre de la referencia
                  (por defecto, azul Boca con borde oro).
      titulo_faja texto de la faja negra (por defecto, el título del par).
      desplazamientos  nombre completo -> (dx, dy, alineación) para rótulos con guía.
    """
    ref_estilo = {"relleno": AZUL_BOCA, "borde": ORO_BOCA, "texto": AZUL_BOCA,
                  **(ref_estilo or {})}
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=FONDO)
    # El área del gráfico sube según cuántas notas hay al pie (cada nota ocupa 0,021).
    abajo = 0.107 + 0.021 * len(notas)
    ax = fig.add_axes([0.065, abajo, 0.90, 0.815 - abajo])
    ax.set_facecolor(FONDO)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(TINTA)
        ax.spines[lado].set_linewidth(1.4)

    xs, ys = list(puntos[par["x"]]), list(puntos[par["y"]])
    if prom:
        xs.append(prom["x"][0])
        ys.append(prom["y"][0])
    ax.set_xlim(*_limites(xs))
    ax.set_ylim(*_limites(ys))
    if par["invertir_x"]:
        ax.invert_xaxis()
    ax.tick_params(colors=TINTA, labelsize=10.5, length=4)
    formato = plt.FuncFormatter(lambda v, _: fmt(round(v, 2)))
    ax.xaxis.set_major_formatter(formato)
    ax.yaxis.set_major_formatter(formato)
    ax.set_xlabel(par["x_label"].upper(), color=TINTA, fontsize=11, labelpad=10)
    ax.set_ylabel(par["y_label"].upper(), color=TINTA, fontsize=11, labelpad=10)

    if prom:  # líneas de promedio, como cuadrantes
        ax.axvline(prom["x"][0], color=LINEA_PROMEDIO, lw=1, zorder=1)
        ax.axhline(prom["y"][0], color=LINEA_PROMEDIO, lw=1, zorder=1)
        ax.text(0.004, prom["y"][0], "Promedio", transform=ax.get_yaxis_transform(),
                color=TINTA_2, fontsize=9, ha="left", va="bottom")
        ax.text(prom["x"][0], 0.008, " Promedio", transform=ax.get_xaxis_transform(),
                color=TINTA_2, fontsize=9, ha="left", va="bottom")

    rotulos = []
    orden = puntos.copy().assign(_ref=puntos["estado"] == "referencia").sort_values("_ref",
                                                                            ascending=False)
    for _, fila in orden.iterrows():
        xy = (fila[par["x"]], fila[par["y"]])
        es_ref = fila["estado"] == "referencia"
        nombre = abreviar(fila["name"]) + (marcas or {}).get(fila["name"], "")
        color = (colores or {}).get(fila["name"], TINTA)
        if es_ref:
            ax.scatter(*xy, s=TAM_REF, color=ref_estilo["relleno"],
                       edgecolors=ref_estilo["borde"], linewidths=BORDE_REF, zorder=5)
            radio = radio_pt(TAM_REF, BORDE_REF)
        else:
            ax.scatter(*xy, s=TAM_PUNTO, color=color, edgecolors=FONDO,
                       linewidths=BORDE_PUNTO, zorder=4)
            radio = radio_pt(TAM_PUNTO, BORDE_PUNTO)
        dx, dy, ha = 0, -6, "center"
        guia = None
        if desplazamientos and fila["name"] in desplazamientos:
            dx, dy, ha = desplazamientos[fila["name"]]
            guia = dict(arrowstyle="-", color=TINTA_2, lw=0.7, shrinkB=radio + 1)
        texto = ax.annotate(nombre, xy, xytext=(dx, dy), textcoords="offset points",
                            ha=ha, va="center", arrowprops=guia,
                            color=ref_estilo["texto"] if es_ref else color,
                            fontsize=11 if es_ref else 8.6,
                            fontweight="bold" if es_ref else "normal", zorder=6)
        rotulos.append((xy, texto, radio))
    _ubicar_nombres(fig, ax, rotulos)

    # Encabezado: título de la pieza a la izquierda, faja con el tema a la derecha.
    fig.text(0.035, 0.935, titulo_pieza, color=TINTA, fontsize=21, fontweight="bold")
    fig.text(0.035, 0.895, subtitulo, color=TINTA_2, fontsize=12.5)
    # Qué mide cada eje, en lenguaje simple (x_ayuda / y_ayuda de la configuración).
    ayudas = [(f"Eje horizontal · {par['x_label'].split(' (')[0]}: ", par.get("x_ayuda")),
              (f"Eje vertical · {par['y_label']}: ", par.get("y_ayuda"))]
    for i, (rotulo, ayuda) in enumerate(a for a in ayudas if a[1]):
        y_txt = 0.862 - 0.021 * i
        t = fig.text(0.035, y_txt, rotulo, color=TINTA, fontsize=10, fontweight="bold")
        fig.canvas.draw()
        ancho = t.get_window_extent().width / fig.bbox.width
        fig.text(0.035 + ancho + 0.003, y_txt, ayuda, color=TINTA_2, fontsize=10)
    fig.add_artist(Rectangle((0.70, 0.895), 0.30, 0.07, transform=fig.transFigure,
                             color=TINTA, zorder=0))
    fig.text(0.975, 0.93, (titulo_faja or par["titulo"]).upper(), color=FONDO, fontsize=24,
             fontweight="bold", ha="right", va="center")

    # Pie: notas con asterisco y fuente.
    # Se apilan de abajo hacia arriba: la fuente siempre queda en la última línea.
    fig.text(0.035, 0.016, fuente, color=TINTA_2, fontsize=9.2)
    for i, nota in enumerate(reversed(notas), start=1):
        fig.text(0.035, 0.016 + 0.021 * i + 0.004, nota, color=TINTA_2, fontsize=9.2)
    fig.text(0.975, 0.03, "pepinalytics", color=AZUL_BOCA, fontsize=20,
             fontweight="bold", ha="right")

    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, facecolor=FONDO)
    plt.close(fig)


# ---------------------------------------------------------------- láminas 01 y 02

# Medidas sobre un lienzo de 1080 × 1350. La versión con 51 puntos conserva el doble
# de resolución para poder ampliar las zonas densas sin perder los nombres.
ESCALA = 2
MARINO = "#0B1D36"
AZUL = "#063FAE"
DORADO = "#FFCC0B"
GRIS = "#344760"
LINEA = "#647B94"


def _px(*valores):
    return tuple(round(v * ESCALA) for v in valores)


@lru_cache(maxsize=96)
def _tipo(estilo: str, tam: int):
    nombres = {"condensada": "bahnschrift", "titulo": "impact", "texto": "segoeui",
               "medio": "seguisb", "negrita": "segoeuib", "marca": "seguibli"}
    archivo = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / (nombres[estilo] + ".ttf")
    if not archivo.is_file():
        # DejaVu Sans es más ancha que Bahnschrift condensada y que Segoe UI.
        factor = {"condensada": .65, "negrita": .8, "medio": .8}.get(estilo, 1)
        tam = round(tam * factor)
        variante = {"texto": "", "marca": "-BoldOblique"}.get(estilo, "-Bold")
        archivo = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / f"DejaVuSans{variante}.ttf"
    tipo = ImageFont.truetype(str(archivo), tam * ESCALA)
    if archivo.stem == "bahnschrift":
        tipo.set_variation_by_axes([700, 80])
    return tipo


def _texto(lienzo, x, y, txt, tam, estilo="medio", color=MARINO, ancla="lt", ancho=0):
    tipo = _tipo(estilo, tam)
    while ancho and tipo.getlength(txt) > ancho * ESCALA and tam > 8:
        tam -= 1
        tipo = _tipo(estilo, tam)
    lienzo.text(_px(x, y), txt, font=tipo, fill=color, anchor=ancla)


@lru_cache(maxsize=1)
def _fondo(foto: Path) -> Image.Image:
    tam = _px(1080, 1350)
    base = Image.new("RGB", tam, "#F8F8F6")
    if not foto.is_file():
        print(f"Aviso: falta {foto}. Se usa el fondo claro sin foto.")
        return base
    with Image.open(foto) as original:
        retrato = ImageOps.fit(original.convert("RGB"), tam, Image.Resampling.LANCZOS,
                               centering=(.975, .5))
    gris = ImageOps.colorize(retrato.convert("L"), black="#C5CBD4", white="#FFFFFF")
    intensidad = np.interp(np.arange(tam[1]) / ESCALA, [0, 100, 290, 810, 980, 1190, 1350],
                           [0, .38, .83, .79, .80, .23, .20])
    mascara = Image.fromarray(np.uint8(255 * intensidad).reshape(-1, 1))
    base.paste(gris, (0, 0), mascara.resize(tam))
    return base


def _cabecera(lienzo, titulo, tema, subtitulo, compacto):
    y = 21 if compacto else 49
    for i, color in enumerate((DORADO, DORADO, "#2F76E2")):
        x = 55 + i * 17
        lienzo.polygon(_px(x, y + 26, x + 9, y, x + 20, y, x + 11, y + 26), fill=color)
    _texto(lienzo, 130, y + 6, titulo.upper(), 29, "condensada", ancho=890)
    palabras = tema.upper().rsplit(" ", 1)
    tam, ancho, base = (77, 526, 143) if compacto else (110, 966, 214)
    while _tipo("titulo", tam).getlength("   ".join(palabras)) > ancho * ESCALA:
        tam -= 1
    x = 54
    for i, palabra in enumerate(palabras):
        _texto(lienzo, x, base, palabra, tam, "titulo", MARINO if i == 0 else AZUL, "ls")
        x += _tipo("titulo", tam).getlength(palabra) / ESCALA + .30 * tam
    if compacto:
        _texto(lienzo, 1025, 76, subtitulo, 32, "negrita", ancla="rt", ancho=425)
        _texto(lienzo, 1025, 118, "Por promedio de percentiles en su liga", 24,
               "medio", GRIS, "rt", 430)
    else:
        _texto(lienzo, 57, 247, subtitulo, 34, ancho=965)


def _decimal(valor, decimales):
    return str(Decimal(str(valor)).quantize(Decimal(1).scaleb(-decimales),
                                            rounding=ROUND_HALF_UP)).replace(".", ",")


def _eje(rotulo):
    return rotulo.replace(", %", " (%)").replace(" / 90", " por 90 minutos")


def _escala(valores, inicio, fin, compacto):
    """Límites lineales. El margen deja espacio para los marcadores de los extremos."""
    lo, hi = min(valores), max(valores)
    if lo == hi:
        lo, hi = _limites(valores)
    if compacto:
        lo, hi = _limites([lo, hi])
    ticks = MaxNLocator(nbins=8 if compacto else 6, steps=[1, 2, 2.5, 5, 10]).tick_values(lo, hi)
    if compacto:
        ticks = [v for v in ticks if lo <= v <= hi]
    else:
        margen = (hi - lo) * .06
        lo = min(lo - margen, ticks[0])
        hi = max(hi + margen, ticks[-1])

    def ubicar(valor):
        return inicio + (valor - lo) * (fin - inicio) / (hi - lo)

    return ubicar, ticks


def _ejes(lienzo, par, grupo, prom):
    compacto = prom is not None
    izq, arriba, der, abajo = (87, 219, 1025, 1073) if compacto else (119, 379, 1010, 921)
    xs, ys = list(grupo[par["x"]]), list(grupo[par["y"]])
    if prom:
        xs.append(prom["x"][0])
        ys.append(prom["y"][0])
    x0, x1 = (der, izq) if par["invertir_x"] else (izq, der)
    x, xt = _escala(xs, x0, x1, compacto)
    y, yt = _escala(ys, abajo, arriba, compacto)
    tam = 22 if compacto else 27
    for v in xt:
        lienzo.line(_px(x(v), abajo, x(v), abajo + 9), fill=LINEA, width=4)
        _texto(lienzo, x(v), abajo + 21, fmt(round(v, 5)), tam, color=GRIS, ancla="mt")
    for v in yt:
        lienzo.line(_px(izq - 10, y(v), izq, y(v)), fill=LINEA, width=4)
        _texto(lienzo, izq - 24, y(v), fmt(round(v, 5)), tam, color=GRIS, ancla="rm", ancho=izq - 30)
    lienzo.line(_px(izq, arriba, izq, abajo, der, abajo), fill=MARINO, width=6)
    rotulo = 28 if compacto else 32
    _texto(lienzo, 56, arriba - (47 if compacto else 55), _eje(par["y_label"]), rotulo, "negrita", ancho=960)
    _texto(lienzo, 1020, abajo + (56 if compacto else 66), _eje(par["x_label"]),
           rotulo, "negrita", ancla="rt", ancho=955)
    limites = (izq, arriba, der, abajo)
    medias = None
    if prom:
        mx, my = x(prom["x"][0]), y(prom["y"][0])
        medias = (mx, my)
        for a in range(izq, der, 14):
            lienzo.line(_px(a, my, min(a + 8, der), my), fill=LINEA, width=3)
        for a in range(arriba, abajo, 14):
            lienzo.line(_px(mx, a, mx, min(a + 8, abajo)), fill=LINEA, width=3)
    coords = [(x(vx), y(vy)) for vx, vy in zip(grupo[par["x"]], grupo[par["y"]])]
    return coords, limites, medias


@dataclass
class _Rotulo:
    nombre: str
    punto: tuple[float, float]
    radio: float
    referencia: bool
    texto: str
    tam: int
    caja: tuple | None = None
    guia: tuple | None = None


def _circulo(dibujo, centro, radio, color):
    x, y = centro
    dibujo.ellipse(_px(x - radio, y - radio, x + radio, y + radio), fill=color)


def _marcador(lienzo, punto, radio, referencia):
    if referencia:
        for proporcion, color in [(1, MARINO), (.87, DORADO), (.56, AZUL)]:
            _circulo(lienzo, punto, radio * proporcion, color)
    else:
        _circulo(lienzo, punto, radio + .8, "#FAFAF8")
        _circulo(lienzo, punto, radio, MARINO)


def _posiciones(radio):
    # Distancia desde el centro del punto hasta el borde más cercano del nombre.
    for extra in (0, 9, 18, 28, 38, 51, 65, 81, 99, 120, 146):
        d = radio + (14 if radio < 4 else 7) + extra
        yield 0, d
        yield 0, -d
        yield d, 0
        yield -d, 0
        for sx, sy in ((1, 1), (-1, -1), (-1, 1), (1, -1)):
            yield sx * d * .71, sy * d * .71
            if extra:
                yield sx * d * .92, sy * d * .38
                yield sx * d * .38, sy * d * .92


def _buscar_sitio(rotulo, ocupacion, limites, medias, rotulos):
    """Prueba posiciones próximas y luego con guía, sin mover el dato."""
    x, y = rotulo.punto
    izq, arriba, der, abajo = limites
    mx, my = medias
    tipo = _tipo("condensada", rotulo.tam)
    a, b, c, d = tipo.getbbox(rotulo.texto)
    w, h = (c - a) / ESCALA, (d - b) / ESCALA
    for dx, dy in _posiciones(rotulo.radio):
        x0 = x + dx - (w if dx < 0 else 0 if dx > 0 else w / 2)
        y0 = y + dy - (h if dy < 0 else 0 if dy > 0 else h / 2)
        x1, y1 = x0 + w, y0 + h
        if x0 < izq + 5 or x1 > der + 2 or y0 < arriba or y1 > abajo - 6:
            continue
        if x0 - 2 < mx < x1 + 2 or y0 - 2 < my < y1 + 2:
            continue
        borde = _px(x0 - 3, y0 - 3, x1 + 3, y1 + 3)
        if ocupacion.crop(borde).getbbox():
            continue
        # No dejar un nombre tan cerca de otro marcador que se confundan.
        if any(otro is not rotulo and
               math.hypot(max(x0 - otro.punto[0], otro.punto[0] - x1, 0),
                          max(y0 - otro.punto[1], otro.punto[1] - y1, 0)) < otro.radio + 9
               for otro in rotulos):
            continue
        # Reservar también el recorrido de la guía. Se deja libre el punto de origen.
        largo = math.hypot(dx, dy)
        ux, uy = dx / largo, dy / largo
        inicio = rotulo.radio + 3
        if any(ocupacion.getpixel(_px(x + t * ux, y + t * uy))
               for t in range(math.ceil(inicio), math.ceil(largo))):
            continue
        rotulo.caja = (x0, y0, x1, y1)
        mascara = ImageDraw.Draw(ocupacion)
        mascara.rectangle(_px(x0 - 6, y0 - 3, x1 + 6, y1 + 3), fill=255)
        if largo > rotulo.radio + 8:
            rotulo.guia = (x + ux * inicio, y + uy * inicio, x + dx - ux * 2, y + dy - uy * 2)
            mascara.line(_px(*rotulo.guia), fill=255, width=6)
        return True
    return False


def _distribuir(grupo, coords, marcas, limites, medias):
    rotulos = []
    for (_, f), punto in zip(grupo.iterrows(), coords):
        ref = f["estado"] == "referencia"
        cerca = min((math.dist(punto, p) for p in coords if p != punto), default=100)
        radio = min(12 if ref else 5, cerca * .42)
        txt = ("Di Lollo" if ref else abreviar(f["name"])) + marcas.get(f["name"], "")
        rotulos.append(_Rotulo(f["name"], punto, radio, ref, txt, 26 if ref else 20))

    def vecinos(r):
        x, y = r.punto
        return sum(1 / (1 + ((x - a) / 65) ** 2 + ((y - b) / 45) ** 2) for a, b in coords)

    orden = sorted(rotulos, key=lambda r: (r.referencia, vecinos(r)), reverse=True)
    mejor, costo = None, math.inf
    for _ in range(16):
        mascara = Image.new("L", _px(1080, 1350))
        dibujo = ImageDraw.Draw(mascara)
        for r in rotulos:
            _circulo(dibujo, r.punto, r.radio + 2, 255)
            r.caja = r.guia = None
        for r in orden:
            if not _buscar_sitio(r, mascara, limites, medias, rotulos):
                # Al reintentar, el nombre más difícil tiene prioridad.
                primero = r
                break
        else:
            largos = [math.dist(r.guia[:2], r.guia[2:]) if r.guia else 0 for r in rotulos]
            penalidad = sum(largo ** 2 for largo in largos)
            if penalidad < costo:
                mejor, costo = [replace(r) for r in rotulos], penalidad
            if max(largos) < 55:
                break
            primero = rotulos[largos.index(max(largos))]
        if primero is orden[0]:
            break
        orden.remove(primero)
        orden.insert(0, primero)
    if mejor is None:
        raise ValueError(f"No hay lugar para el rótulo de {orden[0].nombre}")
    return mejor


def _candidatos(lienzo, grupo, coords, marcas, limites, medias):
    rotulos = _distribuir(grupo, coords, marcas, limites, medias)
    for r in rotulos:
        if r.guia:
            lienzo.line(_px(*r.guia), fill="#435874", width=2)
    for r in rotulos:
        _marcador(lienzo, r.punto, r.radio, r.referencia)
        tipo = _tipo("condensada", r.tam)
        a, b, _, _ = tipo.getbbox(r.texto)
        x, y = _px(*r.caja[:2])
        lienzo.text((x - a, y - b), r.texto, font=tipo, fill=AZUL if r.referencia else MARINO,
                    stroke_width=2, stroke_fill="#F8F8F7")


def _companeros(lienzo, grupo, coords, marcas, limites):
    """Cada compañero lleva apellido y minutos. Reservar ambos renglones juntos."""
    izq, arriba, der, abajo = limites
    radios = [22 if e == "referencia" else 11 for e in grupo["estado"]]
    ocupadas = [Bbox.from_extents(x - r, y - r, x + r, y + r).padded(9)
                for (x, y), r in zip(coords, radios)]
    for (_, f), (x, y), r in zip(grupo.iterrows(), coords, radios):
        ref = f["estado"] == "referencia"
        _marcador(lienzo, (x, y), r, ref)
        nombre = f["name"].partition(" ")[2] or f["name"]
        nombre += marcas.get(f["name"], "")
        minutos = f"{int(f['minutesPlayed'])} min"
        tam = 41 if ref else 37
        w = max(_tipo("negrita", tam).getlength(nombre),
                _tipo("medio", 29).getlength(minutos)) / ESCALA
        h = 73
        lado = 1 if x < (izq + der) / 2 else -1
        posiciones = [(lado, -1), (lado, 0), (0, 1), (0, -1), (-lado, 0), (-lado, -1),
                      (lado, 1), (-lado, 1)]
        if not ref:
            posiciones = [(0, 1), (-lado, 1), (lado, 0), (lado, -1), (0, -1),
                          (-lado, 0), (-lado, -1), (lado, 1)]
        for dx, dy in posiciones:
            tx = x + dx * (r + 16)
            if dy == 0:
                ty = y - h / 2
            elif dy > 0:
                ty = y + (15 if dx else r + 19)
            else:
                ty = y - h + (7 if dx else -r - 13)
            x0 = tx + (dx - 1) * w / 2
            caja = Bbox.from_bounds(x0, ty, w, h)
            if x0 < izq + 8 or caja.x1 > der + 6 or ty < arriba or caja.y1 > abajo - 10:
                continue
            if not any(caja.overlaps(c) for c in ocupadas):
                break
        else:
            raise ValueError(f"Revisar el espacio para {nombre} en el gráfico de compañeros")
        ocupadas.append(caja.padded(12))
        ancla = {-1: "rt", 0: "mt", 1: "lt"}[dx]
        _texto(lienzo, tx, ty, nombre, tam, "negrita", AZUL if ref else MARINO, ancla)
        _texto(lienzo, tx, ty + 47, minutos, 29, "medio", GRIS, ancla)


# Leyendas de las dos cifras de Di Lollo al pie del gráfico de compañeros.
_DESTACADOS = {
    "aerialDuelsWon_p90": ("aéreos ganados", "por 90 minutos"),
    "aerialDuelsWonPercentage": ("de eficacia", "por arriba"),
    "accurateLongBalls_p90": ("largos precisos", "por 90 minutos"),
    "accurateLongBallsPercentage": ("de acierto", "en largo"),
    "accurateFinalThirdPasses_p90": ("pases al último", "tercio por 90"),
    "accuratePassesPercentage": ("de pases", "precisos"),
    "clearances_p90": ("despejes", "por 90 minutos"),
    "interceptions_p90": ("intercepciones", "por 90 minutos"),
    "tackles_p90": ("entradas", "por 90 minutos"),
    "blockedShots_p90": ("bloqueos", "por 90 minutos"),
    "dribbledPast_p90": ("veces regateado", "por 90 minutos"),
    "groundDuelsWonPercentage": ("de duelos en el", "piso ganados"),
}


def _resaltar(lienzo, ref, par):
    for y in (1061, 1193):
        lienzo.line(_px(55, y, 1025, y), fill=LINEA, width=3)
    lienzo.line(_px(600, 1094, 600, 1159), fill=LINEA, width=3)
    _texto(lienzo, 56, 1111, "DI LOLLO", 31, "condensada", ancho=140)
    for eje, inicio, pos, fin in [("x", 215, 371, 579), ("y", 630, 850, 1025)]:
        clave = par[eje]
        pct = par[eje + "_label"].endswith("%")
        valor = _decimal(ref[clave], 1 if pct else 2) + (" %" if pct else "")
        partes = _DESTACADOS.get(clave, (par[eje + "_label"], ""))
        _texto(lienzo, inicio, 1122, valor, 72, "titulo", AZUL, "lm", pos - inicio - 22)
        for j, texto in enumerate(partes):
            _texto(lienzo, pos, 1094 + 36 * j, texto, 28, ancho=fin - pos)


def _pie_companeros(lienzo, grupo, par, minimo, calculados, liga):
    ref = grupo[grupo["estado"] == "referencia"].iloc[0]
    _resaltar(lienzo, ref, par)
    aviso = f"* Menos de {minimo} minutos. " if (grupo["minutesPlayed"] < minimo).any() else ""
    _texto(lienzo, 56, 1221, aviso + "Solo partidos de liga.", 28, ancho=968)
    if calculados:
        _texto(lienzo, 56, 1263, "Para los compañeros se usó total ÷ minutos × 90.",
               25, "texto", GRIS, ancho=715)
    _texto(lienzo, 56, 1303, f"SofaScore  ·  {liga}  ·  Di Lollo al {fecha_datos(grupo)}",
           25, "texto", GRIS, ancho=715)


def _pie_candidatos(lienzo, grupo, prom, marcas):
    lienzo.line(_px(55, 1180, 1025, 1180), fill=LINEA, width=3)
    nx, ny = prom["x"][1], prom["y"][1]
    universo = (f"{nx} candidatos" if nx == ny else
                f"{nx} candidatos en el eje horizontal y {ny} en el vertical")
    for x in range(56, 116, 16):
        lienzo.line(_px(x, 1215, x + 9, 1215), fill=LINEA, width=4)
    _texto(lienzo, 133, 1201, f"Promedios de {universo}.", 26, ancho=890)
    nota = "Solo ligas locales. Compará con cautela entre ligas."
    if marcas:
        nota += "   † Sin score por datos insuficientes."
    _texto(lienzo, 56, 1248, nota, 24, "medio", GRIS, ancho=970)
    temporadas = ", ".join(sorted(grupo["season_label"].dropna().astype(str).unique()))
    _texto(lienzo, 56, 1300, f"SofaScore  ·  {temporadas}  ·  {fecha_datos(grupo)}",
           23, "texto", GRIS, ancho=713)


def _lamina(grupo, par, ruta, cfg, notas, marcas, *, prom=None, calculados=None):
    """Renderizar 01 y 02 sobre la foto, con el detalle de los puntos en el propio PNG."""
    foto = Path(cfg.get("foto", Path.home() / "Downloads" / "di_lollo.jpg"))
    img = _fondo(foto).copy()
    lienzo = ImageDraw.Draw(img)
    ref = grupo[grupo["estado"] == "referencia"].iloc[0]
    liga = "LPF" if ref["league"] == "Argentina Liga Profesional" else ref["league"]
    liga = f"{liga} {ref['season_label']}"
    titulo = cfg["titulo_pieza"]
    if titulo.startswith("¿Quién"):
        titulo = "En caso de venta, ¿quién" + titulo[len("¿Quién"):]
    subtitulo = (f"Di Lollo y los {len(grupo) - 1} mejores" if prom else
                 f"Los centrales de Boca en la {liga}")
    _cabecera(lienzo, titulo, par["titulo"], subtitulo, prom is not None)
    coords, limites, medias = _ejes(lienzo, par, grupo, prom)
    if prom:
        _candidatos(lienzo, grupo, coords, marcas, limites, medias)
        _pie_candidatos(lienzo, grupo, prom, marcas)
    else:
        _companeros(lienzo, grupo, coords, marcas, limites)
        _pie_companeros(lienzo, grupo, par, cfg["minutos_minimos"], calculados, liga)
    _texto(lienzo, 1025, 1283, "pepinalytics", 37, "marca", AZUL, "rt")
    if not prom:
        img = img.resize((1080, 1350), Image.Resampling.LANCZOS)

    info = PngImagePlugin.PngInfo()
    info.add_itxt("Title", f"{titulo} · {par['titulo']} · {subtitulo}")
    info.add_itxt("Author", "pepinalytics")
    info.add_itxt("Source", f"SofaScore · {cfg.get('csv', '')}")
    detalle = [_fuente(grupo), *notas]
    for eje in ("x", "y"):
        detalle.append(f"{par[eje + '_label']} · {par.get(eje + '_ayuda', '')}")
    for _, fila in grupo.iterrows():
        detalle.append(f"{fila['name']} · {fila['league']} {fila['season_label']} · "
                       f"{int(fila['minutesPlayed'])} min · {fila[par['x']]} · {fila[par['y']]}")
    info.add_itxt("Description", "\n".join(detalle))
    ruta.parent.mkdir(parents=True, exist_ok=True)
    img.save(ruta, pnginfo=info)


# ---------------------------------------------------------------- piezas

NOTA_LIGA = ("* Cada métrica es de la liga local del jugador (su competición principal, la de "
             "más minutos): no incluye torneos internacionales ni copas.")


def nombre_corto(etiqueta: str) -> str:
    """'Entradas / 90' -> 'entradas'; 'Duelos en el piso ganados, %' -> 'duelos en el piso ganados'."""
    for corte in (" /", ",", " ("):
        etiqueta = etiqueta.split(corte)[0]
    return etiqueta.strip().lower()


def nota_promedio(prom: dict, total: int, par: dict) -> str:
    """Nota de las líneas de promedio; si a algún eje le faltan candidatos, dice cuántos tienen dato."""
    faltan = [f"{nombre_corto(par[f'{eje}_label'])}: {prom[eje][1]} de {total}"
              for eje in ("x", "y") if prom[eje][1] < total]
    if not faltan:
        return (f"* Líneas de promedio: media de los {total} candidatos "
                "(sin excluidos por scouting ni jugadores de Boca).")
    return ("* Líneas de promedio: media de los candidatos con dato (" + "; ".join(faltan)
            + "), sin excluidos por scouting ni jugadores de Boca.")


def _fuente(df: pd.DataFrame) -> str:
    temporadas = ", ".join(sorted(df["season_label"].dropna().astype(str).unique()))
    return f"Datos: SofaScore · temporada {temporadas} · extracción {fecha_datos(df)}"


def generar_companeros(df: pd.DataFrame, cfg: dict, par: dict, salida: Path) -> Path:
    grupo = df[df["estado"].isin(["referencia", "companero"])]
    grupo, calculados = completar_p90(grupo, [par["x"], par["y"]])
    sin_dato = grupo[grupo[[par["x"], par["y"]]].isna().any(axis=1)]
    grupo = grupo.drop(sin_dato.index)
    minimo = cfg["minutos_minimos"]
    pocos = grupo[grupo["minutesPlayed"] < minimo]
    minutos = " · ".join(f"{abreviar(f['name'])} {int(f['minutesPlayed'])}"
                         for _, f in grupo.sort_values("minutesPlayed",
                                                       ascending=False).iterrows())
    notas = [NOTA_LIGA, f"Minutos en la liga: {minutos}."]
    if len(pocos):
        notas.append(f"* Menos de {minimo} min (el mínimo usado para los candidatos): "
                     "muestra chica, tomar con cautela.")
    if calculados:
        notas.append("Por 90 de " + ", ".join(abreviar(n) for n in calculados)
                     + ": calculado como total ÷ minutos × 90 (el CSV trae sus totales, "
                     "no el valor por 90).")
    if len(sin_dato):
        notas.append("Sin dato en este par: " + ", ".join(abreviar(n) for n in sin_dato["name"]))
    ruta = salida / f"01_companeros_{par['clave']}.png"
    _lamina(grupo, par, ruta, cfg, notas, {n: "*" for n in pocos["name"]}, calculados=calculados)
    return ruta


def generar_dispersion(df: pd.DataFrame, cfg: dict, par: dict, salida: Path) -> Path:
    n = cfg["top_n"]
    mejores = elegir_mejores(df, par, n)
    ref = df[df["estado"] == "referencia"]
    puntos = pd.concat([ref, mejores])
    prom = promedios(df, par)
    notas = [
        NOTA_LIGA,
        f"* Los {len(mejores)} mejores en este par: mayor promedio de los percentiles de las dos "
        "métricas, cada uno calculado dentro de su liga. Ligas distintas: comparar con cautela.",
        nota_promedio(prom, len(candidatos(df)), par),
    ]
    sin_score = mejores[mejores["rank"].isna()]
    if len(sin_score):
        ligas = ", ".join(sorted(sin_score["league"].dropna().unique()))
        notas.append(f"† Sin score en el ranking por datos insuficientes ({ligas}): aparece "
                     "porque es candidato y tiene dato en estas dos métricas.")
    ruta = salida / f"02_dispersion_{par['clave']}.png"
    _lamina(puntos, par, ruta, cfg, notas, {n: "†" for n in sin_score["name"]}, prom=prom)
    return ruta


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--foto", type=Path,
                        help="Foto de fondo (por defecto ~/Downloads/di_lollo.jpg)")
    args = parser.parse_args(argv)
    try:
        cfg = cargar_config(args.config)
        if args.foto is not None:
            if not args.foto.is_file():
                raise ValueError(f"No se encontró la foto {args.foto}")
            cfg["foto"] = args.foto
        df = leer_datos(RAIZ / cfg["csv"])
        validar_columnas(df, cfg["par"])
        salida = RAIZ / cfg["salida"]
        for par in cfg["par"]:
            r1 = generar_companeros(df, cfg, par, salida)
            r2 = generar_dispersion(df, cfg, par, salida)
            print(f"{par['titulo']}: {r1.name}, {r2.name}")
    except (OSError, ValueError, KeyError, tomllib.TOMLDecodeError) as error:
        parser.error(str(error))
    print(f"Listo: {2 * len(cfg['par'])} PNG en {salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
