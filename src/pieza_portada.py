r"""Portada del hilo sobre la búsqueda de un 2 para Boca.

Desde la raíz: .\.venv\Scripts\python.exe .\src\pieza_portada.py
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps, PngImagePlugin

from pieza_dispersiones import (
    CONFIG, ESCALA, RAIZ, _px, _tipo, candidatos, cargar_config, fecha_datos, leer_datos,
)
from pieza_ranking import leer_metricas_rol
from seleccion import filas_con_decision, leer_seleccion, validar_seleccion

ANCHO, ALTO = 1080, 1350
FONDO, AMARILLO = "#06152E", "#FFCD1B"
VOLANTA = "Un 2 para Boca"
TITULO = ("¿Quién podría", "competir con", "Di Lollo", "o reemplazarlo?")


def _fondo(foto: Path) -> Image.Image:
    """Encuadre de la foto horizontal de Di Lollo con el rostro a la derecha."""
    portada = Image.new("RGB", _px(ANCHO, ALTO), FONDO)
    if not foto.is_file():
        print(f"Aviso: no se encontró {foto}. La portada queda sin foto.")
        return portada
    with Image.open(foto) as original:
        imagen = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),
                              _px(ANCHO, 853), method=Image.Resampling.LANCZOS,
                              centering=(.30, .1))

    def transicion(pos, desde, hasta):
        t = np.clip((pos - desde) / (hasta - desde), 0, 1)
        return t * t * (3 - 2 * t)

    x = np.arange(imagen.width, dtype=np.float32) / ESCALA
    y = np.arange(imagen.height, dtype=np.float32)[:, None] / ESCALA
    # Oscurecer la camiseta detrás de la primera línea, sin tapar la cara.
    izquierda = 375 + 237 * transicion(y, 345, 505)
    opacidad = transicion(x, izquierda, izquierda + 290) * (1 - transicion(y, 475, 710))
    mascara = Image.fromarray(np.rint(255 * opacidad).astype("uint8"))
    portada.paste(imagen, (0, 0), mascara)
    return portada


def _texto(dibujo, x, y, texto, tam, ancho, estilo="titulo", color="white", *, expandir=False):
    """Posición por el borde visible para alinear acentos y signos de pregunta."""
    for size in range(tam, 7, -1):
        fuente = _tipo(estilo, size)
        izq, arriba, der, _ = fuente.getbbox(texto)
        if der - izq <= ancho * ESCALA:
            break
    else:
        raise ValueError(f"No hay espacio para {texto}")
    px, py = _px(x, y)
    if expandir and len(texto) > 1:
        avances = [fuente.getlength(letra) for letra in texto]
        espacio = (ancho * ESCALA - sum(avances)) / (len(texto) - 1)
        for letra, avance in zip(texto, avances):
            dibujo.text((round(px) - izq, py - arriba), letra, fill=color, font=fuente)
            px += avance + espacio
        return
    dibujo.text((px - izq, py - arriba), texto, fill=color, font=fuente)


def _marca(d):
    for i, color in enumerate((AMARILLO, AMARILLO, "#2D75DA")):
        x = 59 + 22 * i
        d.polygon(_px(x, 93, x + 12, 58, x + 27, 58, x + 15, 93), fill=color)
    _texto(d, 141, 50, "pepinalytics", 48, 332, "marca", AMARILLO)
    for fila in range(13):
        for col in range(25):
            radio = 2.8 * (1 - col / 25) * (1 - fila / 13)
            if radio > .45:
                x, y = 6 + col * 14, 145 + fila * 14
                d.ellipse(_px(x - radio, y - radio, x + radio, y + radio), fill="#285188")


def componer(foto: Path, cantidades: list[tuple[int, str]]) -> Image.Image:
    lienzo = _fondo(foto)
    d = ImageDraw.Draw(lienzo)
    _marca(d)
    _texto(d, 57, 314, VOLANTA.upper(), 58, 423, "condensada")
    d.rectangle(_px(57, 386, 193, 394), fill=AMARILLO)
    _texto(d, 51, 464, TITULO[0].upper(), 146, 670)
    _texto(d, 51, 625, TITULO[1].upper(), 190, 976)
    _texto(d, 48, 789, TITULO[2].upper(), 236, 978, color=AMARILLO, expandir=True)
    _texto(d, 51, 1007, TITULO[3].upper(), 160, 973)

    d.line(_px(56, 1152, 1024, 1152), fill="#506584", width=2 * ESCALA)
    for x in (382, 726):
        d.polygon(_px(x, 1280, x + 24, 1212, x + 33, 1212, x + 9, 1280), fill=AMARILLO)
    columnas = ((56, 353), (455, 696), (810, 1024))
    for (x, fin), (cantidad, etiqueta) in zip(columnas, cantidades, strict=True):
        numero = str(cantidad)
        ancho = min(_tipo("titulo", 84).getlength(numero) / ESCALA, (fin - x) * .44)
        _texto(d, x, 1208, numero, 84, ancho + 2)
        _texto(d, x + ancho + 20, 1231, etiqueta, 39, fin - x - ancho - 20,
               "condensada", "#BDD1EA")
    return lienzo.resize((ANCHO, ALTO), Image.Resampling.LANCZOS)


def resumen(df, cfg) -> list[tuple[int, str]]:
    ranking = cfg["ranking"]
    metricas = leer_metricas_rol(RAIZ / ranking["rol"])
    seleccion = leer_seleccion(RAIZ / ranking.get("seleccion", "config/seleccion.toml"))
    for aviso in validar_seleccion(seleccion, df):
        print(f"Aviso: {aviso}")
    elegidos = filas_con_decision(seleccion, df, "elegido")
    return [(len(candidatos(df)), "candidatos"), (len(metricas), "métricas"),
            (len(elegidos), "elegidos")]


def generar(df, cfg: dict, salida: Path, foto: Path) -> Path:
    cantidades = resumen(df, cfg)
    portada = componer(foto, cantidades)
    info = PngImagePlugin.PngInfo()
    info.add_itxt("Title", f"{VOLANTA} · {' '.join(TITULO)}")
    info.add_itxt("Author", "pepinalytics")
    info.add_itxt("Source", f"SofaScore · {cfg['csv']}")
    detalle = ", ".join(f"{n} {etiqueta}" for n, etiqueta in cantidades)
    info.add_itxt("Description", f"{detalle}. Fechas de extracción informadas de SofaScore "
                  f"({fecha_datos(df)}).")
    salida.mkdir(parents=True, exist_ok=True)
    ruta = salida / "00_portada.png"
    portada.save(ruta, pnginfo=info)
    return ruta


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--foto", type=Path, help="Foto horizontal de Di Lollo")
    args = parser.parse_args()
    if args.foto and not args.foto.is_file():
        parser.error(f"No se encontró la foto {args.foto}")
    foto = args.foto or Path.home() / "Downloads" / "di_lollo.jpg"
    try:
        cfg = cargar_config(args.config)
        df = leer_datos(RAIZ / cfg["csv"])
        print(generar(df, cfg, RAIZ / cfg["salida"], foto))
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
