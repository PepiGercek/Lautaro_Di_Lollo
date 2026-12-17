r"""Radares individuales y grillas de «¿Quién reemplaza a Di Lollo?».

Desde la raíz: .\.venv\Scripts\python.exe .\src\pieza_radares.py
Se dibujan los percentiles que trae el CSV, en el orden del YAML del rol.
Las decisiones y los comentarios del autor salen de seleccion.toml.
"""

from __future__ import annotations

import argparse
import math
import os
import tomllib
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps, PngImagePlugin

from pieza_dispersiones import CONFIG, RAIZ, cargar_config, fecha_datos, leer_datos
from pieza_ranking import fmt_num, leer_metricas_rol, notas_de
from seleccion import filas_con_decision, leer_seleccion, validar_seleccion

# Las coordenadas se expresan en píxeles de salida. Se dibuja al doble para suavizar los bordes.
ESCALA = 2
AZUL = "#062E75"
AMARILLO = "#FFCF10"
BORDE = "#966700"
OCRE = "#936800"
TINTA = "#122036"
GRIS = "#404C60"
FONDO = "#F5F5F4"

# Claves del YAML. Al cambiar el orden del rol, cada rótulo sigue a su métrica.
ROTULOS = {
    "aerialDuelsWon_p90": "AÉREOS /90", "aerialDuelsWonPercentage": "AÉREOS %",
    "clearances_p90": "DESPEJES", "interceptions_p90": "INTERCEPCIONES",
    "blockedShots_p90": "BLOQUEOS", "tackles_p90": "ENTRADAS",
    "groundDuelsWonPercentage": "DUELOS PISO %", "dribbledPast_p90": "REGATEADO",
    "accurateLongBalls_p90": "LARGOS /90", "accurateLongBallsPercentage": "LARGOS %",
    "accuratePassesPercentage": "PASES %", "accurateFinalThirdPasses_p90": "ÚLTIMO TERCIO",
    "errorLeadToShot+errorLeadToGoal_p90": "ERRORES", "goals_p90": "GOLES",
}
LIGAS = {
    "Argentina Liga Profesional": "LPF", "Brasileirão Série A": "Brasileirão",
    "Mexico LigaMX Apertura": "Liga MX Apertura", "Mexico LigaMX Clausura": "Liga MX Clausura",
    "Colombia Primera A Apertura": "Colombia Apertura",
}


# ---------------------------------------------------------------- datos

def valor_real(fila: pd.Series, clave: str) -> float:
    """Valor real de la métrica (por 90 o %). Las métricas sumadas (a+b_p90) suman sus por 90.

    Si falta alguna parte, devuelve NaN (no se rellena con 0).
    """
    if "+" in clave:
        partes = clave.removesuffix("_p90").split("+")
        valores = [fila.get(f"{p}_p90") for p in partes]
        return float("nan") if any(pd.isna(v) for v in valores) else float(sum(valores))
    v = fila.get(clave)
    return float("nan") if pd.isna(v) else float(v)


def fmt_real(v: float, clave: str) -> str:
    if pd.isna(v):
        return "s/d"
    return f"{fmt_num(v, 1)} %" if clave.endswith("Percentage") else fmt_num(v, 2)


def slug(nombre: str) -> str:
    """'Francisco Álvarez' -> 'alvarez'; 'Santiago Núñez' -> 'nunez' (todo menos el nombre)."""
    partes = nombre.split()
    base = "_".join(partes[1:] if len(partes) > 1 else partes)
    sin_tildes = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    return "".join(c for c in sin_tildes.lower() if c.isalnum() or c == "_")


def percentiles(fila: pd.Series, metricas: list[dict]) -> list[float]:
    return [float(fila[m["pct"]]) if pd.notna(fila.get(m["pct"])) else float("nan")
            for m in metricas]


# ---------------------------------------------------------------- diseño

def _px(*coords: float) -> tuple[int, ...]:
    return tuple(round(c * ESCALA) for c in coords)


@lru_cache(maxsize=128)
def _fuente(tipo: str, tam: int) -> ImageFont.FreeTypeFont:
    nombres = {"titulo": "bahnschrift", "texto": "segoeui", "medio": "seguisb", "marca": "seguibli"}
    archivo = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / (nombres[tipo] + ".ttf")
    if not archivo.is_file():
        from matplotlib import get_data_path

        variante = {"texto": "", "marca": "-BoldOblique"}.get(tipo, "-Bold")
        archivo = Path(get_data_path()) / "fonts" / "ttf" / f"DejaVuSans{variante}.ttf"
    fuente = ImageFont.truetype(str(archivo), tam * ESCALA)
    if archivo.stem == "bahnschrift":
        fuente.set_variation_by_axes([700, 80])
    return fuente


def _texto(im, x, y, texto, tam, color=TINTA, tipo="medio", ancla="lt", ancho=None, **kwargs):
    fuente = _fuente(tipo, tam)
    while ancho and fuente.getlength(texto) > ancho * ESCALA:
        tam -= 1
        fuente = _fuente(tipo, tam)
    ImageDraw.Draw(im).text(_px(x, y), texto, font=fuente, fill=color, anchor=ancla, **kwargs)


def _encabezado(im, x, y, texto, tam, espacio, color, derecha=False):
    """Cabeceras espaciadas con un ancho máximo por jugador."""
    texto = texto.upper()
    while True:
        fuente = _fuente("titulo", tam)
        anchos = [fuente.getlength(c) / ESCALA for c in texto]
        largo = sum(anchos) + espacio * (len(texto) - 1)
        if largo <= 474:
            break
        tam -= 1
    if derecha:
        x -= largo
    dibujo = ImageDraw.Draw(im)
    for letra, ancho in zip(texto, anchos):
        dibujo.text(_px(x, y), letra, font=fuente, fill=color, anchor="ls")
        x += ancho + espacio


def _fondo(ancho: int, alto: int, foto: Image.Image | None) -> Image.Image:
    base = Image.new("RGB", _px(ancho, alto), FONDO)
    if foto is not None:
        recorte = ImageOps.fit(foto, base.size, Image.Resampling.LANCZOS, centering=(.975, .5))
        gris = ImageOps.colorize(recorte.convert("L"), black="#B5B9C1", white="#FFFFFF")
        opacidad = np.interp(np.arange(base.height) * 1350 / base.height,
                             [0, 200, 380, 780, 945, 1050, 1195, 1350],
                             [.20, .38, .53, .48, .27, .045, .03, .02])
        mascara = Image.fromarray(np.uint8(255 * opacidad).reshape(-1, 1))
        base.paste(gris, (0, 0), mascara.resize(base.size))
    return base


def _rotulo(im, texto, pos, angulo, mini):
    tam, ancho = (18, 85) if mini else (36, 182)
    fuente = _fuente("titulo", tam)
    while fuente.getlength(texto) > ancho * ESCALA:
        tam -= 1
        fuente = _fuente("titulo", tam)
    izq, arriba, der, abajo = fuente.getbbox(texto)
    capa = Image.new("RGBA", (der - izq + 8, abajo - arriba + 8))
    ImageDraw.Draw(capa).text((4 - izq, 4 - arriba), texto, font=fuente, fill=TINTA)
    capa = capa.rotate(angulo, expand=True, resample=Image.Resampling.BICUBIC)
    x, y = pos
    im.paste(capa, (x - capa.width // 2, y - capa.height // 2), capa)


def dibujar_radar(im: Image.Image, centro: tuple[int, int], radio: int, metricas: list[dict],
                  ref: pd.Series, cand: pd.Series, color_cand: str, *, mini: bool = False) -> None:
    """Anillos de diez en diez. Un dato faltante interrumpe el contorno en ese eje."""
    cx, cy = centro
    n = len(metricas)
    paso = math.tau / n

    def punto(i, r):
        return _px(cx + r * math.sin(paso * i), cy - r * math.cos(paso * i))

    # Capas locales para que cada radar de la grilla pueda dibujarse por separado.
    lado = radio * ESCALA
    origen = _px(cx - radio, cy - radio)

    def local(p):
        return p[0] - origen[0], p[1] - origen[1]

    capa = Image.new("RGBA", (2 * lado + 1, 2 * lado + 1))
    dibujo = ImageDraw.Draw(capa)
    for nivel in range(10, 0, -1):
        r = round(lado * nivel / 10)
        color = "#77859749" if nivel % 2 == 0 else "#FFFFFF89"
        dibujo.ellipse((lado - r, lado - r, lado + r, lado + r), fill=color)
    for i in range(n):
        dibujo.line([(lado, lado), local(punto(i, radio))], fill="#37486633", width=ESCALA)
    im.paste(capa, origen, capa)

    contornos = []
    for jugador, color, opacidad, borde in ((ref, AZUL, .35, AZUL), (cand, color_cand, .40, BORDE)):
        valores = percentiles(jugador, metricas)
        puntos = [punto(i, radio * v / 100) if pd.notna(v) else None for i, v in enumerate(valores)]
        contornos.append((puntos + [puntos[0]], borde))
        if None not in puntos:
            relleno = Image.new("RGBA", capa.size)
            ImageDraw.Draw(relleno).polygon([local(p) for p in puntos],
                                            fill=color + f"{round(255 * opacidad):02x}")
            im.paste(relleno, origen, relleno)

    dibujo = ImageDraw.Draw(im)
    ancho = round(ESCALA * (2.8 if mini else 4.5))
    for puntos, color in contornos:
        if None not in puntos:
            dibujo.line(puntos, fill=color, width=ancho, joint="curve")
        else:
            for a, b in zip(puntos, puntos[1:]):
                if a and b:
                    dibujo.line([a, b], fill=color, width=ancho)
    for i, m in enumerate(metricas):
        etiqueta = ROTULOS.get(m["clave"], m["label"].upper())
        angulo = ((90 - 360 * i / n) % 180) - 90
        _rotulo(im, etiqueta, punto(i, radio + (22 if mini else 44)), angulo, mini)
    if not mini:
        for v in range(0, 101, 20):
            y = cy - radio * v / 100
            # El contorno de los aéreos puede cruzar la cifra 80.
            if v == 80:
                _texto(im, cx, y, str(v), 28, TINTA, "titulo", "mm",
                       stroke_width=round(ESCALA * 2.5), stroke_fill="#DCD7A8")
            _texto(im, cx, y, str(v), 28, TINTA, "titulo", "mm")


# ---------------------------------------------------------------- salidas

def _liga(fila: pd.Series) -> str:
    return LIGAS.get(fila["league"], fila["league"])


def _minutos(fila: pd.Series) -> str:
    return f"{fmt_num(fila['minutesPlayed'], 0)} min"


def _guardar(im, ruta, titulo, filas, metricas, csv):
    """El detalle de cada perfil queda en el PNG para poder cotejarlo con el CSV."""
    info = PngImagePlugin.PngInfo()
    info.add_itxt("Title", titulo)
    info.add_itxt("Author", "pepinalytics")
    info.add_itxt("Source", f"SofaScore · {csv}")
    detalle = []
    for f in filas:
        detalle.append(f"{f['name']} · {f['stats_team']} · {f['league']} {f['season_label']} · "
                       f"{_minutos(f)} · {f['stats_extracted_at_utc']} · "
                       f"{f.get('decision', 'referencia')}")
        if f.get("justificacion"):
            detalle.append(f["justificacion"])
        detalle.extend(notas_de(f))
        for m, pct in zip(metricas, percentiles(f, metricas)):
            real = fmt_real(valor_real(f, m["clave"]), m["clave"])
            dato = str(pct) if pd.notna(pct) else "s/d"
            detalle.append(f"{m['label']} · {real} · percentil {dato} · peso {m['peso']}")
    info.add_itxt("Description", "\n".join(detalle))
    tam = (im.width // ESCALA, im.height // ESCALA)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    im.resize(tam, Image.Resampling.LANCZOS).save(ruta, pnginfo=info)


def dibujar_ficha(cand: pd.Series, ref: pd.Series, metricas: list[dict], ruta: Path, *,
                  fondo: Image.Image, color_cand: str, csv: str) -> None:
    im = fondo.copy()
    for fila, derecha, color in ((ref, False, AZUL), (cand, True, OCRE)):
        _encabezado(im, 1031 if derecha else 49, 95, fila["name"], 54, 2.2, color, derecha)
        x = 1030 if derecha else 50
        _encabezado(im, x, 147, fila["current_team"], 35, 1.75, color, derecha)
        minutos = _minutos(fila)
        if pd.notna(fila["stats_team"]) and fila["stats_team"] != fila["current_team"]:
            minutos += f" con {fila['stats_team']}"
        _texto(im, x, 169, minutos, 28, GRIS, ancla="rt" if derecha else "lt", ancho=460)

    dibujar_radar(im, (540, 685), 425, metricas, ref, cand, color_cand)
    misma = (ref["league"], ref["season_label"]) == (cand["league"], cand["season_label"])
    if misma:
        guia = f"Percentiles en la {_liga(ref)}. Cuanto más lejos del centro, mejor."
        liga = "Liga Profesional" if _liga(ref) == "LPF" else _liga(ref)
        contexto = f"{liga} {ref['season_label']}"
    else:
        guia = "Percentiles en cada liga. Cuanto más lejos del centro, mejor."
        contexto = " y ".join(f"{_liga(f)} {f['season_label']}" for f in (ref, cand))
    fecha = fecha_datos(pd.DataFrame([ref, cand]))
    _texto(im, 540, 1198, guia, 29, ancla="mt", ancho=976)
    _texto(im, 50, 1267, f"SofaScore  ·  {contexto}  ·  {fecha}", 27, GRIS, "texto", ancho=710)
    _texto(im, 1030, 1255, "pepinalytics", 39, AZUL, "marca", "rt")
    _guardar(im, ruta, f"{ref['name']} y {cand['name']}", [ref, cand], metricas, csv)


def dibujar_resumen(grupo: pd.DataFrame, ref: pd.Series, metricas: list[dict], ruta: Path, *,
                    titulo: str, foto: Image.Image | None, color_cand: str, csv: str) -> None:
    """Dos columnas. El puesto y el score son los de la tabla 03."""
    filas = [fila for _, fila in grupo.iterrows()]
    alto = 360 + 510 * math.ceil(len(filas) / 2)
    im = _fondo(1920, alto, foto)
    dibujo = ImageDraw.Draw(im)
    _texto(im, 70, 63, titulo.upper(), 80, AZUL, "titulo", ancho=925)
    _texto(im, 70, 168, "Percentiles en cada liga. Cuanto más lejos del centro, mejor.", 36)
    referencia = f"{ref['name']}  ·  {_liga(ref)} {ref['season_label']}  ·  {_minutos(ref)}"
    for y, color, etiqueta in [(68, AZUL, referencia), (134, color_cand, "Jugador comparado")]:
        dibujo.line(_px(1150, y + 18, 1220, y + 18), fill=color, width=ESCALA * 12)
        _texto(im, 1242, y, etiqueta, 34, ancho=605)

    for i, fila in enumerate(filas):
        f, c = divmod(i, 2)
        x, y = 70 + 925 * c, 250 + 510 * f
        dibujo.line(_px(x, y, x + 855, y), fill="#BAC2CB", width=ESCALA * 2)
        puesto = f"Puesto {fila['puesto']}  ·  Score {fmt_num(fila['score_adjusted'])}"
        _texto(im, x, y + 85, puesto, 34, GRIS, ancho=393)
        nombre, _, apellido = fila["name"].upper().partition(" ")
        _texto(im, x, y + 160, nombre, 42, OCRE, "titulo", ancho=393)
        _texto(im, x, y + 216, apellido, 66, OCRE, "titulo", ancho=393)
        club = fila["current_team"]
        if pd.notna(fila["stats_team"]) and fila["stats_team"] != club:
            club = f"Datos de {fila['stats_team']}"
        _texto(im, x, y + 308, club, 35, TINTA, ancho=393)
        _texto(im, x, y + 358, f"{_liga(fila)} {fila['season_label']}  ·  {_minutos(fila)}",
               30, GRIS, "texto", ancho=395)
        if fila["decision"] == "mencion":
            _texto(im, x, y + 408, "Mención del autor", 31, AZUL)
        dibujar_radar(im, (x + 630, y + 256), 191, metricas, ref, fila, color_cand, mini=True)

    fecha = fecha_datos(pd.DataFrame([ref, *filas]))
    _texto(im, 70, alto - 78, f"SofaScore  ·  Liga principal de cada jugador  ·  {fecha}",
           33, GRIS, "texto", ancho=1460)
    _texto(im, 1850, alto - 88, "pepinalytics", 48, AZUL, "marca", "rt")
    _guardar(im, ruta, titulo, [ref, *filas], metricas, csv)


# ---------------------------------------------------------------- pieza

def generar(df: pd.DataFrame, cfg: dict, salida: Path, *, foto: Path | None = None) -> list[Path]:
    rk, rd = cfg["ranking"], cfg.get("radares", {})
    metricas = leer_metricas_rol(RAIZ / rk["rol"])
    sel = leer_seleccion(RAIZ / rk.get("seleccion", "config/seleccion.toml"))
    for aviso in validar_seleccion(sel, df):
        print(f"Aviso: {aviso}")
    grupos = {}
    for decision in rd.get("decisiones", ["elegido"]):
        filas = filas_con_decision(sel, df, decision)
        if len(filas):
            filas["decision"] = decision
            grupos[decision] = filas
    if not grupos:
        raise ValueError("No hay jugadores con las decisiones de [radares] en seleccion.toml")
    ref = df[df["estado"] == "referencia"].iloc[0]
    ruta_foto = foto or Path.home() / "Downloads" / "di_lollo.jpg"
    imagen = None
    if foto is not None or ruta_foto.is_file():
        with Image.open(ruta_foto) as archivo:
            imagen = archivo.convert("RGB")
    else:
        print(f"Aviso: falta {ruta_foto}. Se usa fondo claro liso. Indicá la foto con --foto.")
    fondo = _fondo(1080, 1350, imagen)
    estilo = {"color_cand": rd.get("color_candidato", AMARILLO), "csv": cfg["csv"]}
    rutas = []
    for filas in grupos.values():
        for _, cand in filas.iterrows():
            ruta = salida / f"04_radar_{slug(cand['name'])}.png"
            dibujar_ficha(cand, ref, metricas, ruta, fondo=fondo, **estilo)
            rutas.append(ruta)
    if rd.get("resumen", True):
        if "elegido" in grupos:
            ruta = salida / "04_radares_resumen.png"
            dibujar_resumen(grupos["elegido"], ref, metricas, ruta, titulo="Los elegidos",
                            foto=imagen, **estilo)
            rutas.append(ruta)
        otros = [g for d, g in grupos.items() if d != "elegido"]
        if otros:
            resto = pd.concat(otros)
            for parte, inicio in enumerate(range(0, len(resto), 8), start=1):
                trozo = resto.iloc[inicio:inicio + 8]
                sufijo = "" if len(resto) <= 8 else f"_{parte}"
                ruta = salida / f"04_radares_resumen_resto{sufijo}.png"
                categorias = []
                if trozo["decision"].eq("excluido").any():
                    categorias.append("Descartados")
                menciones = trozo["decision"].eq("mencion").sum()
                if menciones:
                    categorias.append("mención" if menciones == 1 else "menciones")
                titulo = " y ".join(categorias) or "Otros perfiles"
                dibujar_resumen(trozo, ref, metricas, ruta, titulo=titulo, foto=imagen, **estilo)
                rutas.append(ruta)
    return rutas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--foto", type=Path,
                        help="Foto de fondo (por defecto ~/Downloads/di_lollo.jpg)")
    args = parser.parse_args(argv)
    try:
        cfg = cargar_config(args.config)
        df = leer_datos(RAIZ / cfg["csv"])
        rutas = generar(df, cfg, RAIZ / cfg["salida"], foto=args.foto)
    except (OSError, ValueError, KeyError, tomllib.TOMLDecodeError) as error:
        parser.error(str(error))
    for r in rutas:
        print(r.name)
    print(f"Listo: {len(rutas)} PNG en {RAIZ / cfg['salida']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
