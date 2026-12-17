r"""Versión vertical de las tablas 03 y 03b y de la dispersión europea.

Desde la raíz: .\.venv\Scripts\python.exe .\src\pieza_tablas.py
Usa los mismos selectores que pieza_ranking y pieza_europa. Solo escribe los cinco PNG.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
from itertools import groupby
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, PngImagePlugin

import pieza_dispersiones as disp
import pieza_europa as europa
import pieza_ranking as ranking
from pieza_dispersiones import AZUL, CONFIG, DORADO, GRIS, MARINO, RAIZ, _px, _texto, _tipo
from pieza_ranking import fmt_num
from seleccion import filas_con_decision, leer_seleccion, validar_seleccion

BLANCO = "#FFFFFF"
APAGADO = "#475568"
ORO = "#775100"
RAYA = "#B7C4D6"


def _grupos(df, cfg):
    """Misma fila de referencia, mismo orden y mismas menciones que en los dos CSV."""
    rk, eu = cfg["ranking"], cfg["europa"]
    lista = ranking.filas_ranking(df, rk["top"], rk.get("incluir_excluidos", True))
    alternativas = europa.filas_europa(df, eu["ligas"], eu["estados"])
    ref = df.loc[df["estado"] == "referencia"].copy().assign(puesto="Ref.", otro_club=False)
    if len(ref) != 1 or lista.empty or alternativas.empty:
        raise ValueError("Se necesitan una referencia y jugadores en las dos tablas.")
    partes = [lista, ref]
    ruta = RAIZ / rk.get("seleccion", "config/seleccion.toml")
    if ruta.exists():
        seleccion = leer_seleccion(ruta)
        for aviso in validar_seleccion(seleccion, df):
            print(f"Aviso: {aviso}")
        menciones = filas_con_decision(seleccion, df, "mencion")
        if not menciones.empty:
            menciones["nota"] = "mención del autor: " + menciones["justificacion"]
            partes.append(menciones.copy().assign(mencion=True))
    return (pd.concat(partes, ignore_index=True),
            pd.concat([alternativas, ref], ignore_index=True))


def _celda(d, x, y, valor, ancho, tam=20, color=MARINO, estilo="condensada", ancla="mm", alto=50):
    """Centrar por la altura visible, incluidos los acentos de los apellidos."""
    txt = str(valor)
    for size in range(tam, 6, -1):
        tipo = _tipo(estilo, size)
        izq, sup, der, inf = tipo.getbbox(txt, anchor=ancla)
        if der - izq <= ancho * disp.ESCALA and inf - sup <= alto * disp.ESCALA:
            break
    else:
        raise ValueError(f"Revisar el espacio de la celda «{txt}»")
    px, py = _px(x, y)
    d.text((px, py - round((inf + sup) / 2)), txt, font=tipo, fill=color, anchor=ancla)


def _titulo(d, cfg, tema, acento, ancho, tam):
    titulo = cfg["titulo_pieza"].replace("¿Quién", "En caso de venta, ¿quién", 1)
    for i, color in enumerate((DORADO, DORADO, "#2F76E2")):
        x = 32 + 15 * i
        d.polygon(_px(x, 41, x + 8, 18, x + 18, 18, x + 10, 41), fill=color)
    _texto(d, 100, 21, titulo.upper(), 26, "condensada", ancho=725)
    _texto(d, 1048, 16, "pepinalytics", 32, "marca", AZUL, "rt", 210)
    while _tipo("titulo", tam).getlength(tema + "   " + acento) > ancho * disp.ESCALA:
        tam -= 1
    _texto(d, 31, 114, tema, tam, "titulo", MARINO, "ls")
    x = 31 + _tipo("titulo", tam).getlength(tema) / disp.ESCALA + tam * .25
    _texto(d, x, 114, acento, tam, "titulo", AZUL, "ls")


def _fila(d, y, paso, f):
    """Fondo translúcido para conservar la foto. El estado también se indica con texto."""
    estado = f["estado"]
    fondo, tinta = "#FFFFFF78", MARINO
    if estado == "referencia":
        fondo, tinta = AZUL, BLANCO
    elif estado == "seguimiento":
        fondo, tinta = "#FFEA9E", MARINO
    elif estado == "excluido_scouting":
        fondo, tinta = "#D6DDE7D0", APAGADO
    d.rectangle(_px(28, y, 1052, y + paso), fill=fondo)
    d.line(_px(28, y + paso, 1052, y + paso), fill=RAYA, width=2)
    if estado == "referencia":
        d.rectangle(_px(28, y, 34, y + paso), fill=DORADO)
        return tinta, BLANCO, DORADO
    return tinta, APAGADO, AZUL if estado == "candidato" else tinta


def _fuente(d, filas, tabla=True):
    temporadas = ", ".join(sorted(filas["season_label"].dropna().astype(str).unique()))
    corte = disp.fecha_datos(filas)
    fuente = f"SofaScore  ·  {temporadas}  ·  {corte}  ·  Solo liga principal"
    if tabla:
        fuente += "  ·  Valores de mercado estimados por SofaScore"
    d.line(_px(30, 1304, 1050, 1304), fill=RAYA, width=2)
    _celda(d, 30, 1324, fuente, 1018, 17 if tabla else 22, GRIS, "medio", "lm")


def _guardar(imagen, ruta, titulo, cfg, filas, columnas, notas):
    info = PngImagePlugin.PngInfo()
    info.add_itxt("Title", f"{cfg['titulo_pieza']} · {titulo}")
    info.add_itxt("Author", "pepinalytics")
    info.add_itxt("Source", f"SofaScore · {cfg['csv']}")
    campos = ["puesto", "estado", "name", "current_team", "league", "season_label",
              "stats_team", "minutesPlayed", "stats_extracted_at_utc", *columnas]
    detalle = filas[campos].to_csv(index=False, lineterminator="\n")
    info.add_itxt("Description", "\n".join([*notas, detalle]))
    imagen.save(ruta, pnginfo=info)


def _mapa(im, d, metricas, fin):
    """Una columna por percentil. Se agrupa en el orden y con los pesos del rol."""
    grupos = [(k, list(g)) for k, g in groupby(metricas, lambda m: m["categoria"])]
    nombres = {"Juego aéreo": "AÉREO", "Defensa del área": "ÁREA", "Duelos 1 vs 1": "1 VS 1",
               "Salida": "SALIDA", "Errores": "ERR.", "Gol": "GOL"}
    paso = (408 - 4 * (len(grupos) - 1)) / len(metricas)
    izq, centros = 644, []
    for categoria, grupo in grupos:
        ancho = paso * len(grupo)
        d.rectangle(_px(izq, 60, izq + ancho, 81), fill=MARINO)
        _celda(d, izq + ancho / 2, 70, nombres.get(categoria, categoria), ancho - 3, 15, BLANCO)
        for m in grupo:
            centro = izq + paso / 2
            centros.append((centro, paso))
            txt = ranking.ROTULOS_CORTOS.get(m["clave"], m["label"]) + f" ×{m['peso']}"
            capa = Image.new("RGBA", _px(fin - 86, paso))
            _celda(ImageDraw.Draw(capa), 3, paso / 2, txt, fin - 92, 15, MARINO,
                   "condensada", "lm")
            capa = capa.transpose(Image.Transpose.ROTATE_90)
            im.paste(capa, _px(izq, 83), capa)
            izq += paso
        izq += 4
    return centros


def _percentil(d, x, y, ancho, alto, valor):
    if pd.isna(valor):
        _celda(d, x, y, "–", ancho - 2, 15, GRIS)
        return
    fondo = tuple(round(255 * canal) for canal in ranking.ESCALA(float(valor) / 100)[:3])
    tinta = BLANCO if fondo[1] < 135 else MARINO
    d.rectangle(_px(x - ancho / 2 + .5, y - alto / 2 + 1, x + ancho / 2 - .5, y + alto / 2 - 1),
                fill=fondo)
    _celda(d, x, y, fmt_num(valor, 0), ancho - 2, 16, tinta)


def tabla_ranking(im, df, filas, cfg, ruta):
    d = ImageDraw.Draw(im, "RGBA")
    metricas = ranking.leer_metricas_rol(RAIZ / cfg["ranking"]["rol"])
    candidatos = disp.candidatos(df)
    ref = filas[filas["estado"] == "referencia"].iloc[0]
    arriba = ranking.superados_por(df, ref["score_adjusted"])
    sin_score = int(candidatos["score_adjusted"].isna().sum())
    _titulo(d, cfg, "RANKING", f"TOP {cfg['ranking']['top']}", 590, 67)
    _celda(d, 32, 139, f"{arriba} candidatos superan a Di Lollo  ·  "
           f"{len(candidatos) - sin_score} con score  ·  {sin_score} sin score",
           592, 21, MARINO, "medio", "lm")
    inicio, fin = 192, 1111
    paso = (fin - inicio) / len(filas)
    centros = _mapa(im, d, metricas, inicio)
    d.rectangle(_px(28, 161, 639, inicio), fill=MARINO)
    for x, titulo, ancho in [(52, "Nº", 36), (191, "JUGADOR  /  CLUB", 220),
                              (371, "LIGA  /  MIN", 118), (479, "VALOR", 75),
                              (580, "SCORE", 103)]:
        _celda(d, x, 176, titulo, ancho, 17, DORADO if titulo == "SCORE" else BLANCO)

    letras, notas = ranking.asignar_letras(filas)
    for i, f in filas.iterrows():
        top = inicio + paso * i
        y = top + paso / 2
        tinta, gris, resalte = _fila(d, top, paso, f)
        es_ref = f["estado"] == "referencia"
        (puesto, jugador, marca, club, liga, edad, nac, pie, valor, contrato,
         minutos, local, coef, score) = ranking._celdas_fila(f, letras[i], es_ref)
        if pd.notna(f.get("mencion")):
            club += "  ·  Mención del autor"
        _celda(d, 52, y, puesto, 36, 21, tinta)
        _celda(d, 81, y - 6.6, jugador.upper(), 221, 20, tinta, ancla="lm", alto=18.5)
        _celda(d, 81, y + 9, club, 179 if marca else 222, 14, gris, "medio", "lm", alto=12.5)
        if marca:
            _celda(d, 304, y + 9, marca, 40, 14, gris, "negrita", "rm", alto=12)
        _celda(d, 371, y - 7, f"{liga}  ·  {minutos}", 122, 17, tinta, alto=15)
        _celda(d, 371, y + 9, f"{edad} años · {nac} · {pie}", 126, 14, gris, alto=12.5)
        _celda(d, 479, y - 7, valor, 78, 17, tinta, alto=15)
        _celda(d, 479, y + 9, contrato, 78, 14, gris)
        _celda(d, 580, y - 6, score, 98, 23, resalte, alto=19)
        _celda(d, 580, y + 10, f"{local} × {coef}", 99, 14, gris, "medio", alto=11.5)
        for (x, ancho), m in zip(centros, metricas):
            _percentil(d, x, y, ancho, paso, f[m["pct"]])

    pesos = sum(m["peso"] for m in metricas)
    reglas = [
        "* Puesto equivalente de los excluidos por scouting. Bajo el valor figura el fin del contrato.",
        f"Score = percentil en la liga × coeficiente. Se ponderan {len(metricas)} métricas "
        f"estandarizadas. Los pesos suman {pesos}.",
        "El mapa muestra percentiles por liga. Más oscuro es mejor. En las métricas con ↓ se invierte el sentido.",
    ]
    for i, regla in enumerate(reglas):
        _celda(d, 31, 1127 + 19 * i, regla, 1016, 16, MARINO, "medio", "lm")
    # Las notas quedan textuales, incluida la justificación de la mención.
    alto = (len(notas) + 1) // 2
    for i, (nota, letra) in enumerate(notas.items()):
        col, fila = divmod(i, alto)
        x, y = 31 + col * 515, 1186 + fila * (112 / alto)
        _celda(d, x, y, letra, 13, 14, AZUL, "negrita", "lm")
        _celda(d, x + 18, y, nota, 484, 13, GRIS, "texto", "lm", alto=12.5)
    _fuente(d, filas)
    columnas = ["score_0_100", "league_coefficient", "score_adjusted", "age_completed",
                "preferred_foot", "all_nationalities", "contract_until", "market_value",
                "nota", "review_flags", *[m["pct"] for m in metricas]]
    _guardar(im, ruta, "Ranking", cfg, filas, columnas, reglas + list(notas))


def _resumen_europa(filas, cfg):
    conteo = filas["estado"].value_counts()
    resumen = (f"{conteo.get('candidato', 0)} candidatos  ·  "
               f"{conteo.get('excluido_scouting', 0)} excluidos  ·  "
               f"{conteo.get('seguimiento', 0)} en seguimiento")
    sin = europa.ligas_sin_jugadores(filas, cfg["europa"]["ligas"])
    return resumen, "Sin registros de " + ", ".join(sin) if sin else ""


def tabla_europa(im, df, filas, cfg, ruta):
    d = ImageDraw.Draw(im, "RGBA")
    grupo = filas[filas["estado"] != "referencia"]
    resumen, faltantes = _resumen_europa(grupo, cfg)
    _titulo(d, cfg, "CENTRALES EN", "EUROPA", 590, 63)
    _celda(d, 1048, 77, resumen, 415, 20, MARINO, "medio", "rm")
    _celda(d, 1048, 105, faltantes, 415, 18, GRIS, "medio", "rm")
    inicio, fin = 169, 1157
    paso = (fin - inicio) / len(filas)
    d.rectangle(_px(28, 135, 1052, inicio), fill=MARINO)
    for x, titulo, ancho in [(58, "Nº", 45), (202, "JUGADOR  /  CLUB ACTUAL", 222),
                              (412, "LIGA  /  TEMP.", 176), (555, "VALOR", 87),
                              (641, "MIN", 67), (709, "PIE", 64), (847, "ESTADO", 196),
                              (1001, "SCORE", 90)]:
        _celda(d, x, 152, titulo, ancho, 18, DORADO if titulo == "SCORE" else BLANCO)
    estados = {"referencia": "Referencia", "candidato": "Candidato",
               "excluido_scouting": "Excluido", "seguimiento": "Seguimiento"}
    for i, f in filas.iterrows():
        top = inicio + paso * i
        y = top + paso / 2
        tinta, gris, resalte = _fila(d, top, paso, f)
        puesto, nombre, club, liga, valor, minutos, pie, score, _ = europa.celdas(
            f, f["estado"] == "referencia")
        _celda(d, 58, y, puesto, 48, 22, tinta)
        _celda(d, 92, y - 6.5, nombre.upper(), 224, 20, tinta, ancla="lm", alto=18)
        _celda(d, 92, y + 9, club, 224, 14, gris, "medio", "lm", alto=11.5)
        _celda(d, 412, y - 6, liga, 171, 18, tinta, alto=16)
        _celda(d, 412, y + 9, f["season_label"], 171, 14, gris, "medio")
        _celda(d, 555, y, valor, 91, 19, tinta)
        _celda(d, 641, y, minutos, 66, 20, tinta)
        _celda(d, 709, y, pie, 64, 18, tinta)
        _celda(d, 847, y - 6 if f["otro_club"] else y, estados[f["estado"]], 196, 19, tinta, alto=16)
        if f["otro_club"]:
            _celda(d, 847, y + 9, f"† Datos de {f['stats_team']}", 196, 14, gris, "medio", alto=12)
        _celda(d, 1001, y, score, 86, 24, resalte)

    notas = ["Nº del ranking general. * Puesto equivalente. † El club actual difiere del de las métricas."]
    for estado in ("seguimiento", "excluido_scouting"):
        motivos = set()
        for _, f in grupo[grupo["estado"] == estado].iterrows():
            if pd.notna(f["nota"]):
                # La columna MIN ya muestra los minutos en la liga de las métricas.
                sufijo = f"; {fmt_num(f['minutesPlayed'], 0)} min en su liga principal"
                motivo = f["nota"].lstrip("* ").removesuffix(sufijo)
                if motivo not in motivos:
                    nombre = f["name"] if estado == "seguimiento" else "Motivo de exclusión"
                    notas.append(f"{nombre} · {motivo}")
                    motivos.add(motivo)
    ligas = cfg["europa"]["ligas"]
    coef = europa.coeficientes(df)
    notas.append("Score = percentil en su liga × coeficiente de liga. "
                 "Escala propia ordenada según Opta Power Rankings.")
    if "Serie A" in coef and "Peru Liga 1" in coef:
        notas.append(europa.nota_coeficiente(df, ligas)[1])
    orden = sorted((liga for liga in ligas if liga in coef), key=coef.get, reverse=True)
    orden += [liga for liga in ("Argentina Liga Profesional", "Peru Liga 1") if liga in coef]
    pares = [f"{liga} {fmt_num(coef[liga], 2)}" for liga in orden]
    corte = (len(pares) + 1) // 2
    notas.extend(["Coeficientes  ·  " + " · ".join(pares[:corte]), " · ".join(pares[corte:])])
    for i, nota in enumerate(notas):
        _celda(d, 32, 1170 + i * (135 / len(notas)), nota, 1016, 17, GRIS, "medio", "lm")
    _fuente(d, filas)
    _guardar(im, ruta, cfg["europa"]["titulo"], cfg, filas,
             ["market_value", "preferred_foot", "score_0_100", "league_coefficient",
              "score_adjusted", "minutes_total", "nota"], notas)


def dispersion_europa(im, filas, cfg, ruta):
    d = ImageDraw.Draw(im)
    par = {**cfg["europa"], "invertir_x": False}
    grupo = filas[filas["estado"] != "referencia"].dropna(subset=[par["x"], par["y"]])
    puntos = pd.concat([filas[filas["estado"] == "referencia"], grupo], ignore_index=True)
    promedios = {e: (grupo[par[e]].mean(), len(grupo)) for e in ("x", "y")}
    _titulo(d, cfg, "LARGOS Y", "AÉREOS", 530, 59)
    _celda(d, 1048, 78, f"Di Lollo y {len(grupo)} centrales de Europa", 468, 26,
           MARINO, "negrita", "rm")
    _celda(d, 1048, 111, "Pases largos y duelos aéreos por 90 minutos", 465, 21, GRIS, "medio", "rm")
    coords, limites, medias = disp._ejes(d, par, puntos, promedios)
    especiales = {f["name"]: f["estado"] for _, f in grupo.iterrows() if f["con_asterisco"]}
    marcas = {n: "*" for n in especiales}
    rotulos = disp._distribuir(puntos, coords, marcas, limites, medias)
    for r in rotulos:
        if r.guia:
            d.line(_px(*r.guia), fill=GRIS, width=2)
    for r in rotulos:
        estado = especiales.get(r.nombre)
        if estado:
            color = ORO if estado == "seguimiento" else APAGADO
            disp._circulo(d, r.punto, r.radio, color)
            if estado == "seguimiento":
                disp._circulo(d, r.punto, r.radio * .68, DORADO)
        else:
            color = AZUL if r.referencia else MARINO
            disp._marcador(d, r.punto, r.radio, r.referencia)
        tipo = _tipo("condensada", r.tam)
        izq, sup, _, _ = tipo.getbbox(r.texto)
        x, y = _px(*r.caja[:2])
        d.text((x - izq, y - sup), r.texto, font=tipo, fill=color,
               stroke_width=2, stroke_fill="#F8F8F7")
    d.line(_px(32, 1174, 1048, 1174), fill=RAYA, width=3)
    minimo = cfg["minutos_minimos"]
    pocos = grupo[grupo["minutesPlayed"] < minimo]
    notas = [f"Las líneas marcan los promedios de los {len(grupo)} centrales de Europa, sin Di Lollo.",
             "* Excluidos en gris y seguimiento en dorado. Compará con cautela entre ligas."]
    if not pocos.empty:
        detalle = "  ·  ".join(f"{f['name']} {int(f['minutesPlayed'])}" for _, f in pocos.iterrows())
        notas.append(f"Menos de {minimo} min en liga  ·  {detalle}")
    for i, nota in enumerate(notas):
        _celda(d, 36, 1197 + i * 40, nota, 1000, 25, MARINO if i == 0 else GRIS, "medio", "lm")
    _fuente(d, puntos, tabla=False)
    _guardar(im, ruta, "Europa · Pases largos y juego aéreo", cfg, puntos,
             [par["x"], par["y"]], [*notas, par["x_ayuda"], par["y_ayuda"]])


# Las dos láminas de 03 se leen en tuits consecutivos, con la misma fila a la misma altura.
_INICIO, _FIN = 228, 1220
_GRIS_EXCLUIDO = "#485970"
_SECUNDARIO = "#455770"
_LINEA = "#B0BFD3"
_LIGA_MOVIL = {
    "Argentina Liga Profesional": "LPF", "Mexico LigaMX Apertura": "Liga MX",
    "Mexico LigaMX Clausura": "Liga MX", "Brasileirão Série A": "Brasileirão",
}
_ROTULOS_MOVIL = {
    "aerialDuelsWon_p90": "Ganados /90", "aerialDuelsWonPercentage": "Ganados %",
    "clearances_p90": "Despejes", "interceptions_p90": "Intercepciones",
    "blockedShots_p90": "Bloqueos", "tackles_p90": "Entradas",
    "groundDuelsWonPercentage": "Piso %", "dribbledPast_p90": "Regateado",
    "accurateLongBalls_p90": "Largos /90", "accurateLongBallsPercentage": "Largos %",
    "accuratePassesPercentage": "Pases %", "accurateFinalThirdPasses_p90": "Último tercio",
    "errorLeadToShot+errorLeadToGoal_p90": "Errores", "goals_p90": "Goles",
}


@lru_cache(maxsize=64)
def _fuente_movil(estilo, tam):
    if estilo not in ("regular", "seminegrita"):
        return _tipo(estilo, tam)
    base = _tipo("condensada", tam)
    if Path(base.path).stem.lower() != "bahnschrift":
        return base
    # Cada peso usa su propia instancia para no cambiar las fuentes de los demás gráficos.
    tipo = base.font_variant()
    tipo.set_variation_by_axes([550 if estilo == "regular" else 640, 80])
    return tipo


class _Lamina:
    """Texto centrado por la caja visible de cada celda, incluidos los rótulos verticales."""

    def __init__(self, imagen, cfg, filas):
        self.im = imagen
        self.d = ImageDraw.Draw(imagen, "RGBA")
        self.paso = (_FIN - _INICIO) / len(filas)
        for j, color in enumerate((DORADO, DORADO, "#2F76E2")):
            x = 29 + j * 15
            self.d.polygon(_px(x, 45, x + 8, 21, x + 19, 21, x + 11, 45), fill=color)
        titulo = cfg["titulo_pieza"].replace("¿Quién", "En caso de venta, ¿quién", 1)
        self.texto(94, 36, titulo.upper(), 26, 634, alinear="l")
        self.texto(1054, 34, "pepinalytics", 34, 260, "marca", AZUL, "r")
        temporadas = sorted(filas["season_label"].dropna().astype(str).unique(),
                            key=lambda s: s.split("/")[0][-2:])
        self.fuente = (f"SofaScore  ·  {' y '.join(temporadas)}  ·  Liga principal  ·  "
                       f"{disp.fecha_datos(filas)}")
        self.d.line(_px(26, 1297, 1054, 1297), fill=_LINEA, width=3)
        self.texto(28, 1322, self.fuente, 23, 1024, "regular", _SECUNDARIO, "l")

    def texto(self, x, y, valor, tam, ancho, estilo="condensada", color=MARINO,
              alinear="c", alto=80, vertical=False):
        txt = str(valor)
        for size in range(tam, 7, -1):
            tipo = _fuente_movil(estilo, size)
            x0, y0, x1, y1 = tipo.getbbox(txt)
            w, h = x1 - x0, y1 - y0
            if w <= ancho * disp.ESCALA and h <= alto * disp.ESCALA:
                break
        else:
            raise ValueError(f"No hay espacio para «{txt}» en la lámina del ranking")
        if vertical:
            capa = Image.new("RGBA", (w, h))
            ImageDraw.Draw(capa).text((-x0, -y0), txt, font=tipo, fill=color)
            capa = capa.transpose(Image.Transpose.ROTATE_90)
            self.im.paste(capa, _px(x - h / (2 * disp.ESCALA), y - w / (2 * disp.ESCALA)), capa)
        else:
            px = round(x * disp.ESCALA - {"l": 0, "c": w / 2, "r": w}[alinear])
            py = round(y * disp.ESCALA - h / 2)
            self.d.text((px - x0, py - y0), txt, font=tipo, fill=color)

    def franja(self, izq, arriba, der, abajo, color):
        self.d.rectangle(_px(izq, arriba, der, abajo), fill=color)

    def fila(self, i, f):
        y = _INICIO + i * self.paso
        centro = y + self.paso / 2
        excluido = f["estado"] == "excluido_scouting"
        if f["estado"] == "referencia":
            self.franja(24, y, 1056, y + self.paso, AZUL)
            self.franja(24, y, 32, y + self.paso, DORADO)
            colores = (BLANCO, BLANCO, DORADO)
        else:
            self.franja(24, y, 1056, y + self.paso, "#D7DFEACC" if excluido else "#FFFFFF75")
            self.d.line(_px(24, y + self.paso, 1056, y + self.paso), fill=_LINEA, width=2)
            colores = (_GRIS_EXCLUIDO,) * 3 if excluido else (MARINO, _SECUNDARIO, AZUL)
        estilo = "regular" if excluido else "condensada"
        self.texto(56, centro, f["puesto"], 30, 45, estilo, colores[2])
        return centro, estilo, colores


def _mencion(filas):
    if "mencion" not in filas:
        return ""
    nombres = filas.loc[filas["mencion"].notna(), "name"]
    return " y ".join(n.partition(" ")[2] or n for n in nombres)


def ranking_simple(im, df, filas, cfg, ruta):
    hoja = _Lamina(im, cfg, filas)
    ref = filas[filas["estado"] == "referencia"].iloc[0]
    arriba = ranking.superados_por(df, ref["score_adjusted"])
    scores = disp.candidatos(df)["score_adjusted"]
    hoja.texto(26, 119, "RANKING", 78, 309, "titulo", MARINO, "l")
    hoja.texto(328, 119, f"TOP {cfg['ranking']['top']}", 78, 215, "titulo", AZUL, "l")
    hoja.texto(1052, 103, f"{arriba} candidatos superan a Di Lollo", 33, 487, alinear="r")
    hoja.texto(1052, 143, f"{scores.count()} con score  ·  {scores.isna().sum()} sin score",
               27, 484, "regular", _SECUNDARIO, "r")
    hoja.franja(24, 185, 1056, _INICIO, MARINO)
    columnas = [(56, 46, "Nº", "c"), (96, 265, "JUGADOR", "l"), (387, 236, "CLUB ACTUAL", "l"),
                (693, 126, "LIGA", "c"), (799, 69, "EDAD", "c"), (882, 82, "MIN", "c"),
                (995, 105, "SCORE", "c")]
    for x, ancho, titulo, alinear in columnas:
        color = DORADO if titulo == "SCORE" else BLANCO
        hoja.texto(x, 206, titulo, 26, ancho, color=color, alinear=alinear)
    cambios = []
    for i, f in filas.iterrows():
        y, estilo, (tinta, gris, acento) = hoja.fila(i, f)
        club = f["current_team"]
        if pd.notna(f["stats_team"]) and f["stats_team"] != club:
            club += "†"
            cambios.append(f"Los {fmt_num(f['minutesPlayed'], 0)} minutos de {f['name']} "
                           f"corresponden a {f['stats_team']}.")
        liga = _LIGA_MOVIL.get(f["league"], ranking.liga_corta(f["league"]))
        hoja.texto(96, y, f["name"], 32, 277, estilo, tinta, "l", 32)
        hoja.texto(387, y, club, 28, 235, "regular", gris, "l", 31)
        hoja.texto(693, y, liga, 27, 124, "regular", gris)
        hoja.texto(799, y, ranking.fmt_edad(f["age_completed"]), 28, 69, "regular", tinta)
        hoja.texto(882, y, fmt_num(f["minutesPlayed"], 0), 28, 79, "regular", tinta)
        peso = "seminegrita" if f["estado"] == "excluido_scouting" else "condensada"
        hoja.texto(995, y, fmt_num(f["score_adjusted"]), 34, 106, peso, acento, alto=32)
    nota = "* Puesto equivalente de los excluidos por scouting."
    mencion = _mencion(filas)
    if mencion:
        nota += f" {mencion} figura como mención del autor."
    hoja.texto(28, 1244, nota, 26, 1024, "regular", MARINO, "l")
    if cambios:
        aviso = cambios[0] if len(cambios) == 1 else "El club actual difiere del de las métricas."
        hoja.texto(28, 1275, "† " + aviso, 26, 1024, "regular", MARINO, "l")
    _guardar(im, ruta, "Ranking de centrales", cfg, filas, ["age_completed", "score_adjusted"],
             [hoja.fuente, nota, *cambios])



def mapa_percentiles(im, filas, cfg, ruta):
    """Mapa por liga con las mismas filas que el ranking y las columnas del rol."""
    hoja = _Lamina(im, cfg, filas)
    metricas = ranking.leer_metricas_rol(RAIZ / cfg["ranking"]["rol"])
    grupos = [(k, list(g)) for k, g in groupby(metricas, lambda m: m["categoria"])]
    nombres = {"Juego aéreo": "AÉREO", "Defensa del área": "DEFENSA DEL ÁREA",
               "Duelos 1 vs 1": "1 VS 1", "Salida": "SALIDA", "Errores": "ERR.", "Gol": "GOL"}
    inicio, espacio = 311, 6
    hoja.texto(27, 92, "PERCENTILES", 49, 271, "titulo", MARINO, "l")
    hoja.texto(27, 144, "EN SU LIGA", 48, 269, "titulo", AZUL, "l")
    hoja.franja(24, 185, inicio - 4, _INICIO, MARINO)
    hoja.texto(56, 206, "Nº", 24, 46, color=BLANCO)
    hoja.texto(96, 206, "JUGADOR", 24, 194, color=BLANCO, alinear="l")
    ancho = (1056 - inicio - (len(grupos) - 1) * espacio) / len(metricas)
    izq, columnas = inicio, []
    for categoria, grupo in grupos:
        total = ancho * len(grupo)
        hoja.franja(izq, 67, izq + total, 101, MARINO)
        hoja.texto(izq + total / 2, 84, nombres.get(categoria, categoria), 23, total - 5,
                   color=BLANCO)
        for m in grupo:
            rotulo = _ROTULOS_MOVIL.get(m["clave"], m["label"])
            hoja.texto(izq + ancho / 2, 164, rotulo, 23, 114, "seminegrita", vertical=True)
            columnas.append((izq, m["pct"]))
            izq += ancho
        izq += espacio

    for i, f in filas.iterrows():
        y = _INICIO + i * hoja.paso
        centro, estilo, colores = hoja.fila(i, f)
        nombre = "Di Lollo" if f["estado"] == "referencia" else disp.abreviar(f["name"])
        hoja.texto(96, centro, nombre, 31, 205, estilo, colores[0], "l", 31)
        for x, columna in columnas:
            valor = f[columna]
            if pd.isna(valor):
                continue
            fondo = tuple(round(255 * v) for v in ranking.ESCALA(float(valor) / 100)[:3])
            hoja.franja(x + .8, y + 1, x + ancho - .8, y + hoja.paso - 1, fondo)
            tinta = BLANCO if fondo[1] < 131 else MARINO
            hoja.texto(x + ancho / 2, centro, fmt_num(valor, 0), 28, ancho - 2, color=tinta, alto=30)
    referencia = _INICIO + hoja.paso * filas.index[filas["estado"] == "referencia"][0]
    for y in (referencia, referencia + hoja.paso):
        hoja.franja(inicio, y - 1.1, 1056, y + 1.1, DORADO)
    notas = [
        "Más oscuro = mejor percentil. En errores y veces regateado, menos es mejor.",
        "Se comparan tasas por 90 o porcentajes. En salida se cuentan los pases precisos.",
        "* Puesto equivalente.",
    ]
    mencion = _mencion(filas)
    if mencion:
        notas[2] += f" {mencion}, mención del autor."
    hoja.texto(28, 1244, notas[0], 25, 1020, "regular", MARINO, "l")
    hoja.texto(28, 1275, notas[1], 25, 1020, "regular", MARINO, "l")
    hoja.texto(1052, 1322, notas[2], 23, 509, "regular", MARINO, "r")
    _guardar(im, ruta, "Percentiles en su liga", cfg, filas, [m["pct"] for m in metricas],
             [hoja.fuente, *notas])


def generar(df, cfg, salida: Path, foto: Path) -> list[Path]:
    lista, europeos = _grupos(df, cfg)
    rutas = [salida / "03_ranking.png", salida / "03b_europa_tabla.png",
             salida / "03b_europa_dispersion.png", salida / "03_ranking_simple.png",
             salida / "03_percentiles.png"]
    fondo = disp._fondo(foto)
    salida.mkdir(exist_ok=True, parents=True)
    tabla_ranking(fondo.copy(), df, lista, cfg, rutas[0])
    tabla_europa(fondo.copy(), df, europeos, cfg, rutas[1])
    dispersion_europa(fondo.copy(), europeos, cfg, rutas[2])
    ranking_simple(fondo.copy(), df, lista, cfg, rutas[3])
    mapa_percentiles(fondo.copy(), lista, cfg, rutas[4])
    return rutas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--foto", type=Path, help="Foto de fondo de Di Lollo")
    args = parser.parse_args()
    if args.foto and not args.foto.is_file():
        parser.error(f"No se encontró la foto {args.foto}")
    cfg = disp.cargar_config(args.config)
    df = disp.leer_datos(RAIZ / cfg["csv"])
    foto = args.foto or Path.home() / "Downloads" / "di_lollo.jpg"
    for ruta in generar(df, cfg, RAIZ / cfg["salida"], foto):
        print(ruta.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
