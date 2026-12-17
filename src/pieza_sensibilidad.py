r"""Sensibilidad del ranking a los pesos de las métricas del rol central para Boca.

Desde la raíz: .\.venv\Scripts\python.exe .\src\pieza_sensibilidad.py
El cálculo reproduce el paso 08 sobre el CSV y el grupo original en SQLite de solo lectura.
"""

import argparse
import re
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, PngImagePlugin

import pieza_dispersiones as disp
from pieza_dispersiones import AZUL, CONFIG, DORADO, MARINO, RAIZ, _px, _texto
from pieza_ranking import fmt_num, leer_metricas_rol
from pieza_tablas import _celda

ORIGEN = RAIZ.parent.parent / "football-scouting-database"
N_SIM = 1000
SEMILLA = 42
CONCENTRACION = 50


def _campo(texto, clave):
    """Leer los campos simples de las configuraciones del origen, sin ejecutar sus scripts."""
    m = re.search(r"^ *" + re.escape(clave) + r": *([^#\n]+)", texto, re.M)
    if not m:
        raise ValueError(f"Falta {clave} en la configuración")
    return m[1].strip()


def _seccion(rol, nombre):
    m = re.search(r"^" + re.escape(nombre) + r":[^\n]*\n((?:[ \t]+[^\n]*\n|\n)+)",
                  rol + "\n", re.M)
    if not m:
        raise ValueError(f"Falta la sección {nombre} en el rol")
    return m[1]


def _lista(texto, clave):
    valor = _campo(texto, clave)
    if not (valor.startswith("[") and valor.endswith("]")):
        raise ValueError(f"Se esperaba una lista en línea para {clave}")
    return [s.strip().strip("\"'") for s in valor[1:-1].split(",") if s.strip()]


def _ligas(busqueda, catalogo):
    grupos = {}
    grupo = None
    for linea in catalogo.splitlines():
        dato = linea.split("#", 1)[0].rstrip()
        if re.fullmatch(r"  [\w-]+:", dato):
            grupo = dato.strip()[:-1]
            grupos[grupo] = []
        elif grupo and dato.startswith("    - "):
            grupos[grupo].append(dato[6:].strip())
    fuera = set(_lista(busqueda, "exclude_leagues"))
    ligas = [lg for g in _lista(busqueda, "league_groups") for lg in grupos[g] if lg not in fuera]
    return list(dict.fromkeys(ligas))


def leer_grupo(origen, rol):
    """Grupo de comparación del paso 08 del origen. No filtrar por edad, país ni valor."""
    busqueda = (origen / _campo(rol, "search")).read_text(encoding="utf-8-sig")
    ligas = _ligas(busqueda, (origen / "config/leagues.yaml").read_text(encoding="utf-8-sig"))
    temporadas = _lista(busqueda, "seasons")
    pool = _seccion(rol, "pool")
    posiciones = set(_lista(pool, "positions_any_of"))
    minimo = int(_campo(pool, "min_minutes"))
    db = origen / "data/db/scouting.sqlite"
    registros = [Path(str(db) + suf) for suf in ("-wal", "-journal")]
    if any(p.exists() and p.stat().st_size for p in registros):
        raise ValueError("La base tiene cambios pendientes. Se necesita una copia consolidada.")
    consulta = f"""
        SELECT s.*, c.name AS league, cs.season_label
        FROM v_sofascore_stats_latest s
        JOIN competition_seasons cs ON cs.competition_season_id = s.competition_season_id
        JOIN competitions c ON c.competition_id = cs.competition_id
        WHERE c.name IN ({','.join('?' for _ in ligas)})
          AND cs.season_label IN ({','.join('?' for _ in temporadas)})
    """
    uri = db.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as con:
        stats = pd.read_sql_query(consulta, con, params=ligas + temporadas)
        perfiles = pd.read_sql_query(
            "SELECT player_id, positions_detailed FROM v_player_latest_profile "
            "WHERE source = 'sofascore'", con)
    # Misma elección de la competición principal que en 08_score_candidates.py.
    stats["_m"] = stats["minutesPlayed"].fillna(-1)
    principal = stats.sort_values("_m", ascending=False).drop_duplicates("player_id")
    principal = principal.merge(perfiles, on="player_id", how="left", validate="one_to_one")
    central = principal["positions_detailed"].fillna("").map(
        lambda s: bool(posiciones.intersection(s.split("|"))))
    return principal[central & (principal["minutesPlayed"] > minimo)].reset_index(drop=True)


def _valores(datos, clave):
    """El paso 08 parte de los totales. Las columnas por 90 del export están redondeadas."""
    columnas = clave.removesuffix("_p90").split("+")
    valor = datos[columnas].sum(axis=1, min_count=len(columnas)).astype(float)
    if clave.endswith("_p90"):
        minutos = datos["minutesPlayed"]
        valor = valor / minutos.where(minutos > 0) * 90
    return valor


def estandarizar(candidatos, grupo, metricas):
    """Candidatos primero, luego la referencia estadística completa, en el mismo orden."""
    datos = pd.concat([candidatos, grupo], ignore_index=True)
    n = len(candidatos)
    columnas = []
    for m in metricas:
        valores = _valores(datos, m["clave"])
        ligas = valores.iloc[n:].groupby(datos["league"].iloc[n:])
        media, desvio = ligas.mean(), ligas.std(ddof=0)
        z = (valores - datos["league"].map(media)) / datos["league"].map(desvio.where(desvio > 0))
        columnas.append(-z if m["invertida"] else z)
    return np.column_stack(columnas)


def puntuar(z, pesos, minimo, coeficientes):
    """Mismo sorteo para los candidatos y el grupo que define sus percentiles."""
    n = len(coeficientes)
    disponibles = np.isfinite(z)
    cubierto = np.einsum("ij,j->i", disponibles, pesos)
    cobertura = cubierto / pesos.sum()
    suma = np.einsum("ij,j->i", np.where(disponibles, z, 0.), pesos)
    valido = (cubierto > 0) & (cobertura >= minimo)
    bruto = np.divide(suma, cubierto, out=np.full(len(z), np.nan), where=valido)
    base = np.sort(bruto[n:][valido[n:]])
    if not len(base):
        raise ValueError("El grupo de comparación quedó sin scores válidos")
    bruto = bruto[:n]
    extremos = np.searchsorted(base, bruto, "left") + np.searchsorted(base, bruto, "right")
    percentil = (extremos * .5 / len(base) * 100).round(1)
    percentil[~valido[:n]] = np.nan
    return bruto.round(3), cobertura[:n].round(3), percentil, (percentil * coeficientes).round(1)


def ordenar(scores, minutos):
    """En el paso 08 se desempata por minutos totales. Cero marca la ausencia de puesto."""
    # Si coinciden también los minutos, conservar el orden del CSV.
    orden = np.lexsort((-minutos, -scores))
    puestos = np.empty(len(scores), dtype=int)
    puestos[orden] = np.arange(1, len(scores) + 1)
    puestos[~np.isfinite(scores)] = 0
    return puestos


def spearman(original, simulado):
    """Correlación de los órdenes restringidos a quienes tienen puesto en ambos rankings."""
    comunes = (original > 0) & (simulado > 0)
    n = int(comunes.sum())
    if n < 2:
        raise ValueError("No hay dos candidatos con puesto en ambos rankings")
    # Los puestos son únicos por el desempate. Quitar ausentes y cerrar los huecos.
    a, b = (v[comunes].argsort().argsort() for v in (original, simulado))
    return 1. - 6. * np.square(a - b).sum() / (n * (n * n - 1))


def simular(z, pesos, minimo, coeficientes, minutos, original):
    if not np.isfinite(pesos).all() or (pesos <= 0).any():
        raise ValueError("Dirichlet requiere pesos positivos y finitos")
    rng = np.random.default_rng(SEMILLA)
    sorteos = rng.dirichlet(pesos / pesos.sum() * CONCENTRACION, size=N_SIM)
    puestos = np.empty((N_SIM, len(original)), dtype=int)
    rhos = np.empty(N_SIM)
    for i, w in enumerate(sorteos):
        scores = puntuar(z, w, minimo, coeficientes)[-1]
        puestos[i] = ordenar(scores, minutos)
        rhos[i] = spearman(original, puestos[i])
    return puestos, rhos


def validar_base(candidatos, scores, puestos):
    """No simular si la base o el rol ya no reproducen el CSV, incluidos sus faltantes."""
    claves = ("score_raw", "score_weight_coverage", "score_0_100", "score_adjusted", "rank")
    for clave, nuevo in zip(claves, (*scores, np.where(puestos, puestos, np.nan)), strict=True):
        iguales = np.isclose(candidatos[clave], nuevo, equal_nan=True, atol=1e-10, rtol=0)
        if not iguales.all():
            nombres = ", ".join(candidatos.loc[~iguales, "name"].head(3))
            raise ValueError(f"El cálculo original difiere en {clave} para {nombres}. "
                             "Revisá el corte de la base, el rol y el CSV antes de simular.")


def resumir(candidatos, puestos, rhos):
    tabla = candidatos[["rank", "sofascore_id", "name", "current_team", "league", "season_label",
                        "minutesPlayed", "score_adjusted"]].copy()
    tabla.columns = ["puesto_original", "sofascore_id", "jugador", "club_actual", "liga",
                     "temporada", "minutos_liga", "score_original"]
    for col in ["puesto_original", "sofascore_id", "minutos_liga"]:
        tabla[col] = tabla[col].astype("Int64")
    tabla["simulaciones"] = len(puestos)
    tabla["con_score"] = (puestos > 0).sum(axis=0)
    for k in (3, 10):
        veces = ((puestos > 0) & (puestos <= k)).sum(axis=0)
        tabla[f"veces_top{k}"] = veces
        tabla[f"pct_top{k}"] = 100 * veces / len(puestos)
    tabla["spearman_mediana_global"] = np.median(rhos)
    return tabla


def analizar(df, rol_path, origen):
    candidatos = disp.candidatos(df).sort_values("rank", kind="stable").reset_index(drop=True)
    rol = rol_path.read_text(encoding="utf-8-sig")
    score = _seccion(rol, "score")
    if _campo(score, "normalize") != "league":
        raise ValueError("Se requiere el rol con normalización por liga")
    minimo = float(_campo(score, "min_weight_coverage"))
    metricas = leer_metricas_rol(rol_path)
    pesos = np.array([m["peso"] for m in metricas], dtype=float)
    grupo = leer_grupo(origen, rol)
    z = estandarizar(candidatos, grupo, metricas)
    coef = candidatos["league_coefficient"].to_numpy(dtype=float)
    minutos = candidatos["minutes_total"].to_numpy(dtype=float)
    if not np.isfinite(coef).all() or not np.isfinite(minutos).all():
        raise ValueError("Faltan coeficientes de liga o minutos para desempatar")
    base = puntuar(z, pesos, minimo, coef)
    original = ordenar(base[-1], minutos)
    validar_base(candidatos, base, original)
    puestos, rhos = simular(z, pesos, minimo, coef, minutos, original)
    podio = puestos[:, (original > 0) & (original <= 3)]
    mismos = ((podio > 0) & (podio <= 3)).all(axis=1)
    tabla = resumir(candidatos, puestos, rhos)
    return tabla, int(mismos.sum()), len(grupo)


def _cabecera(d, tema, acento, detalle):
    for i, color in enumerate((DORADO, DORADO, "#2F76E2")):
        x = 43 + 17 * i
        d.polygon(_px(x, 63, x + 9, 37, x + 21, 37, x + 12, 63), fill=color)
    _celda(d, 112, 51, "UN 2 PARA BOCA   /   SENSIBILIDAD DEL RANKING", 700, 30, ancla="lm")
    _celda(d, 1038, 49, "pepinalytics", 222, 35, AZUL, "marca", "rm")
    tam = 82
    while disp._tipo("titulo", tam).getlength(tema + " " + acento) > 975 * disp.ESCALA:
        tam -= 1
    _texto(d, 40, 166, tema, tam, "titulo", MARINO, "ls")
    x = 40 + disp._tipo("titulo", tam).getlength(tema) / disp.ESCALA
    _texto(d, x + tam * .22, 166, acento, tam, "titulo", AZUL, "ls")
    _celda(d, 44, 213, detalle, 992, 36, ancla="lm")


def _pie(d, cifra, mensaje, detalle, fecha):
    d.rectangle(_px(40, 1088, 1040, 1236), fill=MARINO)
    d.rectangle(_px(40, 1088, 51, 1236), fill=DORADO)
    _celda(d, 192, 1162, cifra, 234, 82, DORADO, "titulo")
    _celda(d, 343, 1132, mensaje, 669, 40, "white", ancla="lm")
    _celda(d, 343, 1193, detalle, 669, 34, "#D7E5FA", ancla="lm")
    n = f"{N_SIM:,}".replace(",", ".")
    _celda(d, 43, 1285, f"{n} simulaciones  ·  Dirichlet  ·  concentración {CONCENTRACION}",
           504, 27, ancla="lm")
    _celda(d, 1038, 1285, f"SofaScore  ·  {fecha}", 480, 27, ancla="rm")


def dibujar_tabla(im, tabla, fecha):
    d = ImageDraw.Draw(im, "RGBA")
    filas = tabla.loc[tabla["puesto_original"].notna()].head(15)
    _cabecera(d, "¿CAMBIA EL", "RANKING?",
              f"Frecuencia en el top 3 y el top 10 de los {len(filas)} primeros del ranking original.")
    d.rectangle(_px(40, 260, 1040, 320), fill=MARINO)
    for x, titulo, ancla in [(88, "Nº", "mm"), (148, "JUGADOR", "lm"), (603, "MIN. LIGA", "mm"),
                             (775, "TOP 3", "mm"), (951, "TOP 10", "mm")]:
        _celda(d, x, 290, titulo, 157, 31, DORADO if x >= 775 else "white", ancla=ancla)
    paso = 735 / len(filas)
    for i, f in enumerate(filas.itertuples()):
        y = 320 + paso * i
        d.rectangle(_px(40, y, 1040, y + paso), fill="#FFFFFFA5" if i % 2 == 0 else "#DAE5F39C")
        centro = y + paso / 2
        _celda(d, 88, centro, f.puesto_original, 65, 36, AZUL)
        _celda(d, 148, centro, f.jugador, 361, 38, ancla="lm")
        _celda(d, 603, centro, f.minutos_liga, 132, 34, "#405470")
        for x, pct in [(775, f.pct_top3), (951, f.pct_top10)]:
            _celda(d, x + 61, centro, f"{fmt_num(pct)} %", 143, 37, AZUL, ancla="rm")
    rho = tabla["spearman_mediana_global"].iloc[0]
    _pie(d, fmt_num(rho, 3), "Mediana de Spearman", "Un valor de 1 indica el mismo orden.", fecha)


def dibujar_barras(im, tabla, mismos, fecha):
    d = ImageDraw.Draw(im, "RGBA")
    filas = tabla[tabla["veces_top3"] > 0].nlargest(15, "veces_top3")
    _cabecera(d, "¿QUIÉN LLEGA", "AL PODIO?",
              f"Los {len(filas)} centrales que más veces entraron en el top 3 al variar los pesos.")
    _celda(d, 44, 285, "JUGADOR", 300, 29, ancla="lm")
    d.rectangle(_px(352, 272, 382, 298), fill=DORADO)
    _celda(d, 395, 285, "Top 3 original", 256, 29, ancla="lm")
    d.rectangle(_px(648, 272, 678, 298), fill=AZUL)
    _celda(d, 692, 285, "Otros candidatos", 340, 29, ancla="lm")
    paso = 735 / len(filas)
    for i, f in enumerate(filas.itertuples()):
        y = 320 + paso * (i + .5)
        _celda(d, 43, y, f.jugador, 291, 35, ancla="lm")
        color = DORADO if pd.notna(f.puesto_original) and f.puesto_original <= 3 else AZUL
        d.rectangle(_px(352, y - 14, 889, y + 14), fill="#D1DCEBD9")
        d.rectangle(_px(352, y - 14, 352 + 537 * f.pct_top3 / 100, y + 14), fill=color)
        _celda(d, 1038, y, f"{fmt_num(f.pct_top3)} %", 135, 37, MARINO, ancla="rm")
    _pie(d, fmt_num(100 * mismos / N_SIM) + " %", "El podio tuvo los mismos nombres",
         "Se cuentan en cualquier orden.", fecha)


def generar(df, cfg, origen, salida, foto):
    tabla, mismos, n_grupo = analizar(df, RAIZ / cfg["ranking"]["rol"], origen)
    fecha = disp.fecha_datos(disp.candidatos(df))
    fondo = disp._fondo(foto)
    cuadro, barras = fondo.copy(), fondo.copy()
    dibujar_tabla(cuadro, tabla, fecha)
    dibujar_barras(barras, tabla, mismos, fecha)

    salida.mkdir(parents=True, exist_ok=True)
    csv = salida / "06_sensibilidad.csv"
    tabla.to_csv(csv, index=False, encoding="utf-8-sig")
    rutas = [csv]
    notas = (
        f"Un 2 para Boca. {len(tabla)} candidatos. Grupo de comparación de {n_grupo} centrales. "
        f"Fechas informadas de extracción ({fecha}). Minutos de liga principal. "
        f"{N_SIM} simulaciones. Semilla {SEMILLA}. Dirichlet con los pesos normalizados del rol "
        f"multiplicados por {CONCENTRACION}. Los porcentajes usan todas las simulaciones. "
        "El Spearman se calcula sobre los candidatos con puesto en ambos rankings. "
        f"El podio original se repitió {mismos} veces, sin importar el orden."
    )
    for clave, titulo, imagen in [("tabla", "¿Cambia el ranking?", cuadro),
                                  ("top3", "¿Quién llega al podio?", barras)]:
        info = PngImagePlugin.PngInfo()
        info.add_itxt("Title", titulo)
        info.add_itxt("Author", "pepinalytics")
        info.add_itxt("Source", f"SofaScore · {cfg['csv']} · {cfg['ranking']['rol']}")
        info.add_itxt("Description", notas + "\n" + tabla.to_csv(index=False, lineterminator="\n"))
        ruta = salida / f"06_sensibilidad_{clave}.png"
        imagen.save(ruta, pnginfo=info)
        rutas.append(ruta)
    print(notas)
    print("Mediana de Spearman", tabla["spearman_mediana_global"].iloc[0])
    return rutas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--origen", type=Path, default=ORIGEN,
                        help="Raíz de football-scouting-database, solo lectura")
    parser.add_argument("--foto", type=Path, help="Foto de fondo de Di Lollo")
    args = parser.parse_args()
    if args.foto and not args.foto.is_file():
        parser.error(f"No se encontró la foto {args.foto}")
    try:
        cfg = disp.cargar_config(args.config)
        df = disp.leer_datos(RAIZ / cfg["csv"])
        foto = args.foto or Path.home() / "Downloads" / "di_lollo.jpg"
        for ruta in generar(df, cfg, args.origen, RAIZ / cfg["salida"], foto):
            print(ruta.name)
    except (OSError, ValueError, KeyError, sqlite3.Error, pd.errors.DatabaseError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
