# Reemplazo de Lautaro Di Lollo · pepinalytics

**[Leer el hilo de pepinalytics en X](https://x.com/pepinalytics/status/2133407916363313476)**

**Pregunta:** si Boca tuviera que reemplazar a Lautaro Di Lollo, ¿qué centrales podrían cubrir su rol?

Primera entrega: Di Lollo (Boca, Liga Profesional 2026, Apertura + Clausura con playoffs) vs. Gustavo Gómez (Palmeiras, Brasileirão Série A 2026).

## Estado

### Pieza «¿Quién reemplaza a Di Lollo?» (SofaScore) · Publicada

La pieza sigue la estructura del hilo de Sudanalytics sobre el reemplazo de Pol Fernández (nov. 2020). **El 15/12/2026 se regeneraron los 33 PNG y los 2 CSV, se corrigieron los rótulos del 1 vs 1 y se armó el [borrador del hilo de X](reports/pieza/hilo_BORRADOR.md).** El 16/12 se separaron el ranking y el mapa en dos tuits y se incorporó la portada al tuit 1. En `reports/pieza/` hay 38 PNG y 3 CSV, incluidas las tres salidas del análisis de sensibilidad (06). El [hilo final](reports/pieza/hilo.md) tiene 33 tuits y recorre la búsqueda de un titular, los compañeros, las dispersiones, el ranking, Europa, la selección y los radares, la sensibilidad del ranking, las conclusiones y las advertencias.

- **Entrada.** [`data/origen/candidatos_di_lollo_graficos.csv`](data/origen/candidatos_di_lollo_graficos.csv) es una copia sin modificar de `C:\Users\emanu\prj\football-scouting-database\exports\candidatos_di_lollo_graficos.csv`. La copia vigente es del 15/12/2026 a las 11:43, y su hash es idéntico al del origen. Tiene 220 filas: 1 referencia, 151 candidatos, 63 `excluido_scouting`, 1 `seguimiento` y 4 compañeros.
  - **Estado `seguimiento` (nuevo, 15/12/2026).** Son jugadores que no pasan la búsqueda pero que el autor quiere mostrar. No tienen `rank`: se usa `rank_equivalente` y la `nota` va como asterisco, igual que con los excluidos. Hoy hay uno: Nehuén Pérez (Porto), con 545 min en total y 373 en su liga principal. Su puesto equivalente es 2\* y su score 75,3. No entra en la tabla 03, porque `pieza_ranking.py` solo agrega a los `excluido_scouting`; aparece solo en la sección Europa.
  - **Cambio del 15/12/2026.** Lucas Martínez Quarta quedó excluido («es de River»). Se agregó a `manual_exclusions` en `football-scouting-database\config\searches\candidatos_di_lollo.yaml`, junto a Paulo Díaz («ex River»). Ahora tiene puesto equivalente 7, desde ese puesto los candidatos suben uno y Facundo Almada entra 15.º.
  - Las exclusiones manuales se cargan en el origen, no acá, para que los puestos de la pieza coincidan con los del CSV. [`data/origen/central_para_boca.yaml`](data/origen/central_para_boca.yaml) es una copia de la configuración del rol, con las métricas, los pesos y el método del score. Si cambian los datos de origen, hay que volver a copiar los dos archivos.
- **Configuración.** [`config/pieza.toml`](config/pieza.toml) define los 6 pares de métricas (juego aéreo, pases largos, salida, defensa del área, duelos y 1 vs 1), `top_n = 50`, los títulos y `minutos_minimos = 900`. En 01 y 02, cada eje indica la métrica y la unidad. Las explicaciones completas de `x_ayuda` e `y_ayuda`, los valores por jugador, los minutos y las notas quedan en los metadatos `Description` del PNG.
- **Portada (00).** [Un 2 para Boca](reports/pieza/00_portada.png) abre con una sola pregunta en cuatro líneas, «¿Quién podría competir con Di Lollo o reemplazarlo?». El apellido va en amarillo. La portada es el único adjunto del tuit 1, que presenta la búsqueda de un central de experiencia como opinión del autor. Los gráficos interiores conservan el título sobre una posible venta.
  - [`src/pieza_portada.py`](src/pieza_portada.py) genera la imagen vertical de 1080 × 1350 con la foto de Di Lollo y las rutas de [`config/pieza.toml`](config/pieza.toml). Cuenta 151 candidatos en el [CSV de SofaScore](data/origen/candidatos_di_lollo_graficos.csv), 14 métricas en el [rol](data/origen/central_para_boca.yaml) y 8 elegidos en la [selección](config/seleccion.toml). El corte queda en los metadatos del PNG.
- **Dispersiones (01 y 02).** El 16/12/2026 se regeneraron los 12 PNG de [`src/pieza_dispersiones.py`](src/pieza_dispersiones.py) en `reports/pieza/`. Tienen formato vertical 4:5, fondo claro con la foto de Di Lollo y el título «En caso de venta, ¿quién reemplaza a Di Lollo?». El punto azul con anillo amarillo identifica a Di Lollo.
  - `01_companeros_<par>.png` (1080 × 1350) compara a Di Lollo con Costa, Pellegrino, Herrera y Figal. Cada nombre lleva sus minutos de liga. Herrera (802 min) y Figal (630) llevan asterisco por tener menos de 900 minutos. Al pie se destacan los dos valores de Di Lollo. Ver [juego aéreo](reports/pieza/01_companeros_aereo.png).
  - `02_dispersion_<par>.png` (2160 × 2700) compara a Di Lollo con los 50 candidatos de mayor promedio en los dos percentiles del par, cada uno calculado dentro de su liga. Las líneas punteadas marcan el promedio de cada eje, calculado con quienes tienen dato entre los 151 candidatos. En entradas, intercepciones y porcentaje de duelos en el piso, el promedio usa 143. Los candidatos sin score llevan †.
  - Los rótulos se ubican según la distancia entre los puntos y el espacio que ocupan los nombres. En [02, mano a mano](reports/pieza/02_dispersion_uno_vs_uno.png), 15 de los 51 llevan guía con el CSV vigente. Se conserva el eje horizontal invertido. Si cambia el CSV, revisar los seis pares tras regenerar las imágenes.
- **Diseño vertical de 03 y 03b (16/12/2026).** [`src/pieza_tablas.py`](src/pieza_tablas.py) genera cinco PNG en formato 4:5 (2160 × 2700) con la foto de Di Lollo. Lee [el CSV de SofaScore](data/origen/candidatos_di_lollo_graficos.csv), [el rol](data/origen/central_para_boca.yaml), [la configuración](config/pieza.toml) y [la selección](config/seleccion.toml). Reutiliza las funciones de selección de filas de `pieza_ranking.py` y `pieza_europa.py`. Para actualizar solo el diseño, corré `.\.venv\Scripts\python.exe .\src\pieza_tablas.py`. Los CSV quedan intactos.
- **Tabla del ranking (03).** [`src/pieza_ranking.py`](src/pieza_ranking.py) genera el CSV y la versión apaisada de la tabla. Las tres versiones verticales comparten las 26 filas del CSV en el mismo orden.
  - El tuit 12 lleva el [ranking simple](reports/pieza/03_ranking_simple.png) con puesto, jugador, club actual, liga, edad, minutos y score. El tuit 13 lleva el [mapa de percentiles](reports/pieza/03_percentiles.png) con las 14 métricas por jugador. Cada imagen va sola para aprovechar el ancho del celular.
  - La [tabla completa](reports/pieza/03_ranking.png) queda para consulta fuera del hilo. Las tres imágenes incluyen los siguientes grupos.
    - Los 15 primeros candidatos.
    - Los 9 excluidos con puesto equivalente hasta 15 figuran en gris con un asterisco. Son Ávila 1*, Zalazar y Cabrera 2*, Carabajal 6*, Martínez Quarta 7*, J. I. Díaz 10*, F. Sánchez y P. Díaz 13*, y Barboza 14*.
    - Di Lollo como referencia.
    - Gustavo Gómez como mención del autor, debajo de Di Lollo. Su puesto es el 68.º de 143 con un score de 40,3.
  - `reports/pieza/03_ranking.csv`, con las mismas filas.
  - La tabla completa muestra el score de liga y su coeficiente debajo del score final. Su mapa agrupa los 14 percentiles por categoría, con los pesos del YAML del rol, que suman 24. El color más oscuro indica un percentil más alto. Las letras junto al club remiten a las notas textuales al pie.
  - Di Lollo tendría 71,1, y 6 candidatos lo superan.
- **Alternativas en Europa (03b).** [`src/pieza_europa.py`](src/pieza_europa.py) usa la sección `[europa]` de la configuración y genera el CSV y las dos imágenes apaisadas. Se toma la columna `league` de las métricas para identificar a los centrales de ligas europeas.
  - La [tabla de Europa](reports/pieza/03b_europa_tabla.png) reúne a 16 candidatos, 11 excluidos y 1 jugador en seguimiento, más Di Lollo como referencia. Informa el puesto general, club actual, liga, temporada, valor, minutos, pie, estado y score. El asterisco identifica puestos equivalentes. Nehuén Pérez figura en amarillo y los excluidos en gris.
    - Los siete jugadores con métricas de otro club llevan † al lado del club actual. Debajo del estado se indica con qué club se registraron los datos.
    - Al pie se explica el score: percentil en su liga × coeficiente de liga, una escala propia de Perú 0,65 a Premier 1,00 ordenada según Opta Power Rankings. Lleva el ejemplo 60 en la Serie A = 54 contra 60 en Perú = 39.
    - En el CSV no hay jugadores de la Ligue 1, y la tabla lo dice.
  - La [dispersión de Europa](reports/pieza/03b_europa_dispersion.png) cruza pases largos precisos por 90 (horizontal) y aéreos ganados por 90 (vertical). Di Lollo va en azul con anillo amarillo, los excluidos en gris y el seguimiento en dorado. Las medias se calculan sobre los 28 centrales europeos. Al pie se señalan las muestras de menos de 900 minutos.
  - `reports/pieza/03b_europa.csv`, con club actual, club de las métricas y coeficiente.
  - Para regenerar todo, ejecutá `pieza_tablas.py` después de `pieza_ranking.py` y `pieza_europa.py`. Así se actualizan el ranking simple y el mapa, y se recupera el formato vertical de la tabla completa y de las dos imágenes de Europa.
  - La sección 1b de las [conclusiones](reports/pieza/05_conclusiones.md) analiza Europa. Ningún candidato europeo supera el score de Di Lollo. El mejor es Mina, puesto 22 con 64,8.
- **Selección del autor (parte 4).** [`config/seleccion.toml`](config/seleccion.toml) guarda las decisiones del autor. El código no completa ni cambia ningún texto.
  - `[contexto] objetivo`: «Tiene que ser el central titular de Boca».
  - Los 15 primeros, cada uno con `decision` y `justificacion`.
    - **Elegidos (8):** Álvarez, Pereira, Clever Ferreira, Porozo, Jappert, Ferraresi, S. Núñez y Mosquera.
    - **Descartados (7):** Barrionuevo, Capasso, Angulo, Peña, Arboleda, Barreiro y Almada, cada uno con su justificación.
  - Gómez figura como `mencion`: «Por el común de la gente es el ideal; es el nombre que siempre suena».
  - [`src/seleccion.py`](src/seleccion.py) controla el archivo contra el CSV. Frena si hay una decisión inválida, un descarte o una mención sin justificación, o un ID repetido o inexistente. Si el puesto no coincide con el CSV, solo avisa.
  - **Decisiones del autor (15/12/2026).** Clever Ferreira queda como `elegido` con la justificación «Termino 11 en su zona». Va con los elegidos en los radares y en el hilo. Nehuén Pérez (`seguimiento`) aparece solo en Europa (03b), fuera de la tabla 03 y de la selección. Se conserva el criterio de `pieza_ranking.py`. Ningún jugador de Europa pasa a la selección.
- **Radares (04).** [`src/pieza_radares.py`](src/pieza_radares.py) lee el CSV de SofaScore, el orden de las métricas del YAML del rol, [`config/seleccion.toml`](config/seleccion.toml) y la sección `[radares]` de [`config/pieza.toml`](config/pieza.toml). El 15/12 se regeneraron las 16 fichas y las dos grillas en formato vertical 4:5. Di Lollo va en azul `#062E75` al 35 % de opacidad y el jugador comparado en amarillo `#FFCF10` al 40 %. Los contornos son sólidos.
  - Las 16 fichas `reports/pieza/04_radar_<apellido>.png` (1080 × 1350) muestran los clubes, los minutos y los 14 percentiles de cada jugador en su liga. El pie indica las temporadas y el corte. La [ficha de Mosquera](reports/pieza/04_radar_mosquera.png) distingue entre su club actual, Sporting Kansas City, y sus 1188 minutos con FC Juárez. Los valores, pesos, decisiones, justificaciones y notas quedan en los metadatos `Description` del PNG. La tabla lateral se retiró para darle espacio al radar.
  - La [grilla de elegidos](reports/pieza/04_radares_resumen.png) reúne a los 8 elegidos, incluido Clever Ferreira. La [grilla de descartados y mención](reports/pieza/04_radares_resumen_resto.png) reúne a los 7 descartados y a Gómez. Cada grilla mide 1920 × 2400 y se lee de izquierda a derecha en dos columnas.
  - Para reproducir el fondo se usa la foto de Di Lollo en `C:\Users\emanu\Downloads\di_lollo.jpg`. Si la movés, indicá la ruta con `--foto`. Si falta la foto predeterminada, el generador avisa y deja el fondo claro liso. El diseño usa Bahnschrift y Segoe UI de Windows. Si faltan, usa DejaVu Sans.
  - «Errores» suma `errorLeadToShot` y `errorLeadToGoal` por 90, como define el rol. Son pocos casos por jugador: Clever Ferreira tiene 2 que terminaron en gol y 1 en remate, y eso lo deja en el percentil 6. Los jugadores sin errores quedan alrededor del percentil 82 por el empate, no en 100.
- **Advertencias que van en los gráficos.**
  - Cada métrica es de la liga local del jugador, es decir, su competición principal. No incluye torneos internacionales ni copas: en el CSV no aparece ninguna.
  - Ligas distintas: comparar con cautela.
  - La fuente es SofaScore, con temporadas 2026, 25/26 y 26/27 según la liga. Las fechas de extracción informadas van del 11/12/2026 al 14/12/2026. En el [CSV de origen](data/origen/candidatos_di_lollo_graficos.csv) falta `stats_extracted_at_utc` para los cuatro compañeros. Para confirmar su fecha, consultar el registro de `extraction_id = 3` en `football-scouting-database` (solo lectura). La fecha que muestra 01 corresponde a Di Lollo.
- **Cálculo hecho acá.** El CSV trae los totales de los compañeros, pero no sus valores por 90. Se calculan como total ÷ minutos × 90, la misma fórmula del origen, y el gráfico lo aclara. Una prueba confirma que la fórmula reproduce los valores por 90 de Di Lollo que trae el CSV.
- **Datos faltantes: 8 candidatos sin score.** Los 8 son de la liga uruguaya: Ignacio Rodríguez, Ramiro Brazionis, Lucas Ferreira, Eduardo Agüero, Emanuel Gularte, Nahuel Herrera, Angel Morosini y Mateo Rivero.
  - Tienen `estado = candidato`, con `rank`, `score_raw`, `score_0_100` y `score_adjusted` vacíos y `score_note` = «sin score: datos insuficientes».
  - Les faltan intercepciones, entradas, % de duelos en el piso y errores. Eso deja un `score_weight_coverage` de 0,75, menor al mínimo de 0,8, así que **el ranking tiene 143 candidatos, no 151**.
  - En las dispersiones aparecen donde tienen dato, marcados con †, por ejemplo L. Ferreira en juego aéreo. En entradas y en % de duelos en el piso el promedio usa 143 candidatos, y la nota del gráfico lo dice.
  - Para completarlos hay que revisar, en el proyecto de origen, la extracción de SofaScore de la liga uruguaya (columnas `interceptions`, `tackles`, `groundDuelsWonPercentage`, `errorLeadToShot` y `errorLeadToGoal`).
- **Lectura.**
  - En juego aéreo Di Lollo es el mejor de los centrales de Boca y queda arriba a la derecha entre los candidatos.
  - En 1 vs 1 es el más regateado de los 51 que se ven en el gráfico (0,57 por 90).
- **Lectura de los radares.**
  - Los 8 elegidos superan a Di Lollo en despejes e intercepciones, que son sus percentiles más bajos (17 y 11).
  - Di Lollo supera a los 8 en % de duelos aéreos ganados (98) y en pases al último tercio (93). En % de pases (96) solo lo supera Porozo (98).
  - Gómez supera a Di Lollo en 4 de 14 métricas: despejes, intercepciones, veces regateado y errores. Queda bajo en salida (21 en largos/90 y 17 en último tercio) y en duelos en el piso (15).
- **Sensibilidad del ranking (06).** [La tabla](reports/pieza/06_sensibilidad_tabla.png) muestra a los 15 primeros del ranking original. [Las barras](reports/pieza/06_sensibilidad_top3.png) muestran a los 15 con mayor frecuencia en el top 3. El [CSV completo](reports/pieza/06_sensibilidad.csv) contiene los 151 candidatos. Las imágenes se revisaron a 390 px de ancho. El tuit 28 lleva la tabla y el 29, las barras. Las decisiones del autor se mantienen.
  - **Datos.** [`src/pieza_sensibilidad.py`](src/pieza_sensibilidad.py) utiliza el [CSV local](data/origen/candidatos_di_lollo_graficos.csv) y los pesos del [rol](data/origen/central_para_boca.yaml). Las extracciones informadas de los candidatos van del 11 al 14/12/2026. Para reproducir el paso 08 del origen se parte de los totales y minutos de la liga principal antes del redondeo por 90. Los coeficientes se mantienen como figuran en el CSV.
  - **Grupo de comparación.** El CSV local no contiene a todos los centrales de referencia. Se leen `config/searches/candidatos_di_lollo.yaml`, `config/leagues.yaml` y `data/db/scouting.sqlite` de `C:\Users\emanu\prj\football-scouting-database` en solo lectura. Se obtuvieron 1.340 centrales con posición DC y más de 900 minutos en su competición principal. La normalización usa el promedio y el desvío poblacional por liga. Si el proyecto cambia de ubicación, agregá `--origen` con la ruta de su raíz al comando de 06.
  - **Control previo.** Se reprodujeron los 143 puestos y los 8 casos sin puesto. Si difieren el puntaje bruto, la cobertura, el percentil, el puntaje ajustado o el puesto de algún candidato, el generador se detiene antes de escribir las salidas. Para recuperar este corte se necesita la misma base del origen (SHA-256 `d1b2713ae844f24e61b0b47d7a8dea0d369dc7c286f75a695f32c408e34ffddc`).
  - **Simulación.** Se hicieron 1.000 sorteos con `numpy.random.default_rng(42)` y Dirichlet con `alpha = 50 × pesos / suma(pesos)`. Los 14 pesos del rol suman 24. Cada sorteo aplica los mismos pesos a candidatos y grupo de comparación. Se recalculan cobertura, puntajes, percentiles de rango medio y ajuste por liga. El desempate es por minutos totales y, si persiste, por el orden del CSV.
  - **Faltantes.** Los porcentajes se calculan sobre las 1.000 pruebas. La columna `con_score` indica en cuántas cada central alcanzó la cobertura mínima de 0,8. Los 8 sin puesto original superaron el umbral en 219 sorteos y nunca entraron en el top 10. Sus métricas faltantes siguen vacías. Los excluidos, el seguimiento, la referencia y los compañeros quedan fuera de la lista de candidatos.
  - **Lectura.** La mediana de Spearman fue 0,935. Es una medida global, calculada en cada prueba sobre los 143 jugadores con puesto en ambos rankings y repetida en el CSV como `spearman_mediana_global`. Se repitieron Barrionuevo, Álvarez y Pereira en el podio en 212 pruebas, de las cuales 96 conservaron el orden exacto. Los porcentajes indican sensibilidad a la ponderación elegida. Para evaluar la estabilidad entre temporadas hacen falta datos de otros períodos con la misma metodología.
- **Verificación.** Pasan 59 pruebas, entre ellas las de [`tests/test_pieza.py`](tests/test_pieza.py), [`tests/test_ranking.py`](tests/test_ranking.py), [`tests/test_seleccion.py`](tests/test_seleccion.py), [`tests/test_radares.py`](tests/test_radares.py), [`tests/test_europa.py`](tests/test_europa.py) y [`tests/test_sensibilidad.py`](tests/test_sensibilidad.py).
  - En 06 se contrastaron las frecuencias del top 3 y del top 10 y la mediana de Spearman con un segundo cálculo independiente. Las 1.000 simulaciones sumaron 3.000 y 10.000 lugares, respectivamente. Se verificaron los datos incluidos en ambos PNG contra el CSV de resultados.
  - El 15/12 revisé a ojo las dos imágenes de Europa: no hay rótulos pisados.
  - Se revisaron la tabla, las 16 fichas y las dos grillas de radares.
  - La primera regeneración con el CSV vigente reprodujo los 35 archivos byte por byte. Tras corregir los rótulos, solo cambió `02_dispersion_uno_vs_uno.png`. Se contrastaron los 51 nombres y sus coordenadas con el CSV y se revisaron los cruces de textos, puntos, guías y promedios. Pasaron las 50 pruebas después del ajuste.
  - Tras el rediseño pasaron las 50 pruebas. Se verificaron los 18 PNG y las posiciones de los 14 percentiles de ambos perfiles en cada ficha y cada radar de las grillas contra el CSV. La [ficha de Álvarez](reports/pieza/04_radar_alvarez.png) coincide píxel por píxel con la prueba de diseño local aprobada.
  - El 16/12 pasaron las 50 pruebas después de actualizar 01 y 02. Se comprobaron los 336 puntos, los promedios y la dirección de los ejes con el CSV. Se revisaron las posiciones de los nombres, los marcadores y las guías en los 12 PNG, y la generación en memoria con la tipografía alternativa. El ranking, Europa y los radares se mantuvieron sin cambios.
  - El 16/12 pasaron las 50 pruebas después del rediseño de 03 y 03b. Se cotejaron las 26 filas del ranking y las 29 de Europa con sus CSV. Se verificaron los 364 percentiles del mapa, los 29 puntos de la dispersión y las dos líneas de promedio con la copia de origen. Se revisaron los rótulos y se comprobó que los dos CSV conservaran su contenido.
  - El 16/12 se volvió a ejecutar `pieza_tablas.py` con las dos imágenes nuevas. Pasaron las 50 pruebas. Se cotejaron las 26 filas de ambas imágenes con el CSV del ranking y los 364 percentiles con el CSV de origen. El ranking simple y el mapa coinciden píxel por píxel con las pruebas de diseño locales aprobadas. También se comprobó la generación en memoria con DejaVu Sans. La tabla completa, los dos PNG de Europa y los CSV conservaron su contenido.
  - Tras ajustar el título de la portada pasaron las 50 pruebas. Se verificó que el PNG se reproduce píxel por píxel con la foto original, se contrastaron las tres cifras del pie con las entradas y se comprobaron los 28 adjuntos de la versión previa a incorporar la sensibilidad.
- **Textos finales.** El [hilo](reports/pieza/hilo.md) y las [conclusiones](reports/pieza/05_conclusiones.md) incorporan las tres correcciones aprobadas sobre los originales de Descargas. Se conservaron el [borrador del hilo](reports/pieza/hilo_BORRADOR.md) y el [borrador de conclusiones](reports/pieza/05_conclusiones_BORRADOR.md). En ambos finales, el objetivo y las 9 justificaciones coinciden literalmente con [seleccion.toml](config/seleccion.toml). No se encontró ningún script que genere o valide estos borradores.
- **Hilo de X.** Se verificaron los 33 tuits en orden. Se contó el texto de cada cita, incluida la numeración y los saltos de línea. El más largo es el 31, con 276 caracteres. Los 30 adjuntos existen y abren correctamente, con un máximo de 2 por tuit. El 30 contiene la lectura futbolística y el 33 cierra con lo aprendido.
  - Se cotejaron las cifras con el [CSV de origen](data/origen/candidatos_di_lollo_graficos.csv), el [rol](data/origen/central_para_boca.yaml), los [resultados de sensibilidad](reports/pieza/06_sensibilidad.csv) y los metadatos de los gráficos de 06. Los 212 podios coincidentes sobre 1.000 simulaciones equivalen al 21,2 %. Los datos externos confirmados por el autor se trataron por separado.
  - El hilo incluye las dos grillas y fichas individuales de los 8 elegidos en orden de ranking y de Gómez como mención. Los 7 descartados aparecen solo en la grilla del resto y sus justificaciones van en los tuits 25 y 26.
  - **Vista móvil.** Se revisaron la portada, el ranking simple, el mapa de percentiles y las dos imágenes de sensibilidad a 390 px de ancho. Cada tuit de 03, 03b y 06 con imagen lleva un solo adjunto. Conviene ampliar para leer las notas al pie y los valores del mapa.
- **Correcciones aprobadas.** Se contrastaron estas tres líneas con el CSV de origen. Los demás pasajes de los textos finales se conservaron sin cambios.
  - [Tuit 31, línea 267](reports/pieza/hilo.md#L267). La Liga incluye 8 registros de 25/26 y 1 de 26/27 (Boselli). Hay una temporada principal por jugador, pero en esa liga figuran dos.
  - [Conclusiones, línea 239](reports/pieza/05_conclusiones.md#L239). De los 4 compañeros, Costa (1650 min) y Pellegrino (923) superan los 900 minutos. Herrera (802) y Figal (630) quedan por debajo.
  - [Conclusiones, línea 256](reports/pieza/05_conclusiones.md#L256). Con 0 errores, el percentil es 81,8 en la LPF. En el CSV va de 61,0 en Colombia a 92,6 en el Brasileirão.
- **Dos precisiones de método pendientes de revisión.** En la [línea 44](reports/pieza/05_conclusiones.md#L44), las métricas se estandarizan por liga y el percentil del score bruto se obtiene contra el grupo completo. En la [línea 202](reports/pieza/05_conclusiones.md#L202), el 7 de Martínez Quarta es el puesto equivalente en el CSV vigente. Su campo `rank` está vacío.
- **Cierre de la publicación.** El [commit `b7f189a`](https://github.com/PepiGercek/Lautaro_Di_Lollo/commit/b7f189af9252b7105cb0b1c74da9c8164587019d) conserva los textos, los gráficos y los datos de la entrega. Para consultar la pieza, usá el enlace a X al inicio de este README.

Para comparar los textos desde la raíz en PowerShell, usá `git diff --no-index`. Funciona también en una carpeta sin repositorio Git. El código de salida 1 indica que los archivos difieren.

```powershell
git diff --no-index -- .\reports\pieza\hilo_BORRADOR.md .\reports\pieza\hilo.md
git diff --no-index -- .\reports\pieza\05_conclusiones_BORRADOR.md .\reports\pieza\05_conclusiones.md
```

Desde la raíz del proyecto, en PowerShell, estos comandos regeneran los PNG y CSV de `reports/pieza/` y ejecutan las pruebas.

```powershell
.\.venv\Scripts\python.exe .\src\pieza_portada.py
.\.venv\Scripts\python.exe .\src\pieza_dispersiones.py
.\.venv\Scripts\python.exe .\src\pieza_ranking.py
.\.venv\Scripts\python.exe .\src\pieza_europa.py
.\.venv\Scripts\python.exe .\src\pieza_tablas.py
.\.venv\Scripts\python.exe .\src\pieza_radares.py
.\.venv\Scripts\python.exe .\src\pieza_sensibilidad.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Para reproducir el diseño de 00, 01, 02, 03, 03b, 04 y 06 se usa `C:\Users\emanu\Downloads\di_lollo.jpg`. Si falta la foto predeterminada, los generadores avisan y usan un fondo liso, azul oscuro en la portada y claro en los demás gráficos. En Windows, las tablas y dispersiones usan Impact, Bahnschrift y Segoe UI. Si faltan, se usa DejaVu Sans. Para indicar la ruta de la foto en PowerShell, usá los siguientes comandos.

```powershell
.\.venv\Scripts\python.exe .\src\pieza_portada.py --foto "$HOME\Downloads\di_lollo.jpg"
.\.venv\Scripts\python.exe .\src\pieza_dispersiones.py --foto "$HOME\Downloads\di_lollo.jpg"
.\.venv\Scripts\python.exe .\src\pieza_tablas.py --foto "$HOME\Downloads\di_lollo.jpg"
.\.venv\Scripts\python.exe .\src\pieza_radares.py --foto "$HOME\Downloads\di_lollo.jpg"
.\.venv\Scripts\python.exe .\src\pieza_sensibilidad.py --foto "$HOME\Downloads\di_lollo.jpg"
```

### Trabajo anterior: Di Lollo vs. Gómez y preselección (Pctile)

- **Radar vigente.** Di Lollo y Gómez, diez métricas de Pctile, «Últimos 365 días al 10/12/2026». El [CSV del radar](data/processed/comparacion_di_lollo_gomez_pctile.csv) contiene las tasas y porcentajes publicados. El comando de abajo lo lee y regenera el [PNG](reports/radar_di_lollo_gomez_pctile.png).
- **Piloto listo.** El [CSV de centrales](data/processed/centrales_piloto_pctile.csv) tiene ocho jugadores, cuatro por liga, con Di Lollo y Gómez marcados como referencias. Usé fichas Pctile del mismo corte, posición `CB` y un piso de 900 minutos. Cada fila incluye su fuente y el enlace a la ficha. Las dos referencias coinciden con el radar en minutos, partidos y tasas.
- **Verificación.** El radar regenerado coincide con el PNG previo y las cinco pruebas del proyecto pasaron. El validador del piloto comprobó las dos tasas, los IDs únicos, la ventana, la fuente y las referencias.
- **Dispersión lista.** [`src/dispersion_pctile.py`](src/dispersion_pctile.py) valida y lee el [CSV del piloto](data/processed/centrales_piloto_pctile.csv) y genera el [PNG de la dispersión](reports/dispersion_aereos_largos_pctile.png). Ejes: `aereos_ganados_p90` en X y `largos_acertados_p90` en Y, con las tasas publicadas por Pctile.
  - Mantiene el estilo del radar: Di Lollo con círculo dorado y Gómez con cuadrado azul, más grandes.
  - El resto lleva la forma y un tono apagado del color de su liga.
  - Las líneas punteadas marcan los valores de Di Lollo (3,74 y 3,27).
  - El gráfico advierte que son ligas distintas y que la muestra es un piloto, no la liga completa.
  - Pasan las 8 pruebas: 5 del radar y 3 de la dispersión, en [`tests/test_dispersion.py`](tests/test_dispersion.py).
- **Lectura del piloto.** Ningún central de la muestra supera a Di Lollo en aéreos ganados por 90: el más cercano es Gastón Ávila, con 2,84. En pases largos acertados lo superan Ávila (6,27), Vinicius (4,22), Ferraresi (4,08) y Rivero (4,05). Gómez queda por debajo de Di Lollo en ambos ejes (2,81 y 1,94).
- **Preselección vigente.** El [CSV de scouting](data/processed/preseleccion_centrales_pctile.csv) contiene cinco candidatos sudamericanos sin nacionalidad brasileña y a Di Lollo como referencia. Incluye las diez métricas del radar, minutos, distancia en los ejes, nacionalidad, estimaciones de valor y contratos con enlaces. El [criterio de selección](#preselección-para-video) indica cómo reproducir la criba en las dos vistas de Pctile.
- **Lista corta y radares de contraste listos.** [`src/preseleccion_pctile.py`](src/preseleccion_pctile.py) lee el [CSV de scouting](data/processed/preseleccion_centrales_pctile.csv). Antes de graficar valida la ventana, los IDs y los rangos, y que Di Lollo coincida con el CSV del radar vigente. Genera tres PNG en `reports/`:
  - [Tabla de la lista corta](reports/preseleccion_centrales_tabla.png). Muestra prioridad, edad, pie, nacionalidad, minutos y los dos ejes con la diferencia frente a Di Lollo, más la distancia. También incluye el valor de Pctile con su fecha de observación, el valor externo con moneda, fuente y fecha, y el contrato con su fuente. La renovación de Clever va marcada con nota al pie.
  - [Di Lollo vs. Ronaldo Dejesús](reports/radar_di_lollo_vs_dejesus_pctile.png) y [Di Lollo vs. Alexander Barboza](reports/radar_di_lollo_vs_barboza_pctile.png) muestran diez métricas de los últimos 365 días al 10/12/2026, con la **misma escala por eje en los dos radares**. Cada conteo va de 0 al máximo de los tres jugadores +20% y cada porcentaje de 0 a 100.
  - `dibujar_radar` acepta ahora escalas y estilos externos. Sin ellos, el radar Di Lollo vs. Gómez se regenera píxel por píxel idéntico.
  - Pasan 14 pruebas. La preselección valida la nacionalidad antes de generar los PNG. [Pruebas de la lista corta](tests/test_preseleccion.py)
- **Lectura de los radares.**
  - **Dejesús** iguala a Di Lollo en largos acertados (3,29 contra 3,27) y en recuperaciones (4,73 contra 4,77). Despeja más (6,76 contra 4,84) y lo supera en intercepciones (1,32 contra 0,94). Cede en éxito aéreo (66,2% contra 72,7%), en precisión de pase (81,6% contra 87,8%) y en volumen de pase (41,41 contra 63,90 pases completos).
  - **Barboza** supera a Di Lollo en largos acertados (3,58 contra 3,27) e intercepciones (1,64 contra 0,94). Tiene menor efectividad en largos (36,4% contra 43,4%) y gana 3,32 aéreos por 90 frente a 3,74. Su pie zurdo cambia los ángulos de salida que conviene revisar.
- **Pendiente de este trabajo.** Revisar los partidos completos con la [guía de video](#qué-verificar-en-video), empezando por Dejesús y Barboza. Para comparar con otro candidato, pasá su ID de Pctile con `--candidatos`. La escala común se recalcula con todos los IDs que se pasen.

Desde esta carpeta, en PowerShell:

```powershell
.\.venv\Scripts\python.exe .\src\radar_pctile.py
.\.venv\Scripts\python.exe .\src\validar_piloto_pctile.py
.\.venv\Scripts\python.exe .\src\dispersion_pctile.py
.\.venv\Scripts\python.exe .\src\preseleccion_pctile.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

- El comando de la lista corta lee `data/processed/preseleccion_centrales_pctile.csv` y escribe `reports/preseleccion_centrales_tabla.png`. Grafica por defecto los dos primeros de `prioridad_video` y produce `reports/radar_di_lollo_vs_dejesus_pctile.png` y `reports/radar_di_lollo_vs_barboza_pctile.png`. Para elegir otros, por ejemplo `--candidatos 22114 90512 22403`, genera un radar `radar_di_lollo_vs_<apellido>_pctile.png` por cada uno, todos con la misma escala.

- Entrada de la dispersión: `data/processed/centrales_piloto_pctile.csv`. El script corre el validador antes de graficar y se detiene si el CSV no pasa.
- Salida de la dispersión: `reports/dispersion_aereos_largos_pctile.png`. Para otra ruta, usá `--salida-png`.

Para ampliar el piloto, usá la posición, el club y la liga que muestra Pctile. Cargá los campos `Aerials won` y `Accurate long balls` en unidades por 90 junto con los minutos de la misma ficha y corte. [Metodología de Pctile](https://pctile.com/about)

Codex y Claude Code comparten el flujo de inicio y cierre de [AGENTS.md](AGENTS.md). [CLAUDE.md](CLAUDE.md) importa ese archivo.

## Preselección para video

Consulté la ventana móvil de **365 días al 10/12/2026**. Pctile generó el corte a las **12:58:39 de Argentina** (15:58:39 UTC en los metadatos). Las dos vistas usan centrales (`CB`), un mínimo de 900 minutos, aéreos ganados por 90 en X y pases largos acertados por 90 en Y. La referencia del filtro es Di Lollo, con **3,74 y 3,27** en 2.696 minutos. [Vista LPF](https://www.pctile.com/explore?group=CB&league=Liga+Profesional+de+F%C3%BAtbol&x=aerials_won&y=accurate_long_balls&min=900&pin=22023) · [Vista Brasileirão](https://www.pctile.com/explore?group=CB&league=Brasileir%C3%A3o+Serie+A&x=aerials_won&y=accurate_long_balls&min=900) · [Metadatos](https://www.pctile.com/data/meta.json)

1. Los datos de las dos vistas traían 127 centrales de LPF y 90 del Brasileirão. Con 900 minutos y ambos ejes informados quedaron 94 y 66, respectivamente. Para la búsqueda de refuerzos quedaron 88 y 58 tras excluir a los jugadores de Boca y las filas que Pctile marca como mezcla de ligas. [Datos de LPF](https://www.pctile.com/data/browse/CB__liga-profesional-de-futbol.json) · [Datos de Brasileirão](https://www.pctile.com/data/browse/CB__brasileirao-serie-a.json)
2. Apliqué el filtro de nacionalidad sudamericana sin nacionalidad brasileña a los jugadores de ambas ligas. Según la nacionalidad publicada en Pctile, quedaron 87 centrales de LPF y 15 del Brasileirão elegibles para medir cercanía.
3. Medí la distancia a Di Lollo con `√(((aéreos − 3,74) / 3,74)² + ((largos − 3,27) / 3,27)²)`. El límite exploratorio de 0,25 dejó 13 centrales de LPF y uno del Brasileirão, Alexander Barboza. Cada eje pesa lo mismo en proporción al valor de referencia.
4. Revisé las otras ocho métricas del radar, el volumen de largos intentados y el volumen y éxito en duelos. Priorizo a los que sostienen alguna parte del rol con un patrón útil para video. Por ejemplo, Fabio Pereyra casi iguala los dos ejes (3,74 y 3,26), pero registra 2,17 recuperaciones y 29,14 pases completos por 90 frente a 4,77 y 63,90 de Di Lollo. Clever entra como alternativa aérea y su menor precisión queda explícita. La prioridad de video combina lectura táctica con cobertura de minutos. Las tasas también reflejan el contexto de equipo y liga.

| Prioridad | Central | Club según Pctile | Nacionalidad | Min | Aéreos /90 | Largos acertados /90 | Motivo para mirar |
|---|---|---|---|---:|---:|---:|---|
| 1 | Ronaldo Dejesús | Lanús | Paraguay | 1.504 | 3,17 | 3,29 | Iguala el volumen de largos y se acerca en recuperaciones (4,73). Baja a 81,6% de pase. |
| 2 | Alexander Barboza | Palmeiras | Argentina y Uruguay | 2.086 | 3,32 | 3,58 | Suma intercepciones (1,64) y entradas intentadas (2,16). Su volumen de largos viene con 36,4% de acierto. |
| 3 | Bruno Cabrera | Newell's | Argentina | 1.198 | 3,53 | 3,98 | Aéreo cercano, 68,1% de éxito aéreo y 4,96 despejes. Completa 34,11 pases por 90. |
| 4 | Santiago Núñez | Estudiantes de La Plata | Argentina | 1.680 | 3,05 | 3,75 | Completa largos al 49,0% y tiene 84,8% de precisión de pase. Registra 7,66 despejes por 90. |
| 5 | Clever Ferreira | Atlético Tucumán | Paraguay | 2.011 | 4,21 | 2,86 | Supera a Di Lollo en aéreos y duelos ganados (6,71). Registra 66,8% de pase y 30,6% en largos. |

El [CSV](data/processed/preseleccion_centrales_pctile.csv) conserva edad al corte, pie hábil, nacionalidad, valor y contrato por jugador, con los enlaces de cada verificación. Los valores Pctile están en EUR y quedaron observados al 10/12/2026. Pctile no publica la fecha individual de tasación, que queda vacía. Cada candidato tiene además una estimación externa en moneda original con fecha de revisión o de publicación, según la fuente. Las estimaciones son orientativas para la revisión de mercado. [Metodología de Pctile](https://pctile.com/about) · [Modelo de valor de Footbase](https://footbase.org/about)

- **Clever Ferreira.** Pctile conserva el vencimiento del 31/12/2026. Para la revisión usá el 31/12/2029, fecha de la firma anunciada el 05/12/2026 según la cobertura del comunicado del club. [La Tribuna Amateur](https://lta.com.ar/es-oficial-atletico-tucuman-compro-a-clever-ferreira) · [La Gaceta](https://www.lagaceta.com.ar/nota/amp/1165780/deportes/clever-ferreira-firmo-nuevo-contrato-atletico-tucuman-hasta-2029.html)
- **Alexander Barboza.** Nació en Argentina y se nacionalizó uruguayo. Palmeiras confirmó vínculo hasta diciembre de 2028 con opción de un año más. Sus minutos del corte incluyen a Botafogo y Palmeiras, ambos en el Brasileirão. [Nacionalidad](https://ge.globo.com/google/amp/futebol/times/palmeiras/noticia/2026/07/17/argentino-de-nascimento-barboza-escolhe-o-uruguai-e-sonha-com-convocacoes-para-a-selecao.ghtml) · [Contrato](https://www.palmeiras.com.br/noticias/alexander-barboza-e-do-palmeiras-hora-de-fazer-minha-historia-aqui/)

## Qué verificar en video

Mirar partidos completos en dos contextos, uno con salida presionada y otro con más posesión. Anotar lado en la zaga, altura de la línea y el resultado de cada acción. En los aéreos, separar duelos en campo abierto de centros al área y registrar quién recoge la segunda pelota. En los largos, distinguir cambio de frente, pase a la espalda y despeje, y registrar si el compañero queda en condiciones de seguir la jugada.

| Central | Pregunta para el video |
|---|---|
| Ronaldo Dejesús | ¿Recupera adelantando la línea o cerrando de atrás? Ver si encuentra el cambio de frente cuando lo presionan y cómo defiende el espacio a su espalda. |
| Alexander Barboza | ¿La salida zurda abre el lado débil y qué pasa cuando el rival tapa su pie hábil? Revisar clips por club y su cobertura cuando el lateral salta. |
| Bruno Cabrera | ¿Puede sostener una salida de más volumen? Ver recepciones de espaldas y largos después de atraer al delantero. |
| Santiago Núñez | ¿Los largos precisos rompen una línea o buscan un receptor libre sin presión? Separar esos pases de los despejes desde bloque bajo. |
| Clever Ferreira | ¿Conserva la ventaja aérea fuera del área propia? Revisar orientación corporal, primer pase después de recuperar y pérdidas al intentar un cambio largo. |

## Para Claude

Los dos contrastes vigentes salen de `data/processed/preseleccion_centrales_pctile.csv`. El comando de la lista corta los dibuja con Di Lollo (ID `22023`), diez métricas y la misma escala por eje. El rótulo es **«Últimos 365 días al 10/12/2026»**.

- **Ronaldo Dejesús (ID `22114`).** Primer contraste por sus largos acertados (3,29) y recuperaciones (4,73), casi idénticos a Di Lollo (3,27 y 4,77). El radar debería mostrar cuánto ceden el éxito aéreo, de 72,7% a 66,2%, y la precisión de pase, de 87,8% a 81,6%. [Ficha Pctile](https://www.pctile.com/player/22114)
- **Alexander Barboza (ID `3876`).** Segundo contraste por cercanía en los dos ejes y salida zurda. Conservá los dos ejes de largos: acierta 3,58 por 90 con 36,4% de efectividad, frente a 3,27 y 43,4% de Di Lollo. [Ficha Pctile](https://www.pctile.com/player/3876)

## Fuentes evaluadas (consulta 2026-12-10)

| Fuente | Acceso automatizado | Decisión |
|---|---|---|
| FotMob (vía LanusStats) | `robots.txt` prohíbe `/api/*` para bots genéricos. Los términos (`fotmob.com/tos.txt`) prohíben la extracción automática y la descarga sistemática o masiva de datos. | No se scrapea. Se puede **leer la ficha del jugador** y transcribir los totales a mano. |
| SofaScore (vía LanusStats) | No se pudieron leer sus términos: la página los carga con JavaScript. | No se usa hasta confirmar que lo permiten. |
| Soccer Data API | El endpoint de estadísticas de jugador devolvió `401 UNAUTHORIZED` sin `SOCCER_DATA_KEY`. La documentación publica cobertura de ambas ligas y endpoints de temporada y partido. | Importador de totales de temporada disponible. |
| El Gráfico | `robots.txt` lo permite. Todavía no revisé si publica tablas con estas acciones por jugador; en el proyecto anterior se usó para un historial puntual. | Pendiente de revisar; no se usa por ahora. |
| FootyMetrics | Fichas públicas. La de Gómez devolvió HTTP 200 desde Python. | Fuente de minutos y métricas de ambos jugadores, consultada el 10 de diciembre de 2026. |
| Pctile | Fichas públicas con tasas por 90 y porcentajes para la ventana móvil. | Fuente del radar vigente y del piloto de centrales al 10/12/2026. |

Se toma **un solo proveedor para las dos fichas**, con minutos y acciones de esa misma fuente. La primera comparación carga [Di Lollo](https://www.footymetrics.com/players/370201/lautaro-di-lollo) (30 PJ, 2682 min) y [Gómez](https://www.footymetrics.com/players/333120/gustavo-gomez) (31 PJ, 2684 min). FotMob publica 2683 min para Gómez en esos mismos 31 PJ. El [registro de partidos de Di Lollo](https://fbref.com/en/players/7b58c3c3/matchlogs/2026/c21/Lautaro-Di-Lollo-Match-Logs) identifica las rondas eliminatorias de ambos torneos.

## Entorno Python

El radar funciona con el `.venv` principal (Python 3.14.8). LanusStats 2.1.13 requiere Python anterior a 3.14. Su importación se verificó en el entorno auxiliar del proyecto con Python 3.13.15:

```powershell
.\.venv\lanusstats-3.13\Scripts\python.exe -c "import LanusStats; from importlib.metadata import version; print(version('LanusStats'))"
```

## Carga por torneos desde CSV

`data/raw/centrales_segmentos.csv` admite una fila por jugador y segmento. Para Di Lollo se puede cargar el total de Apertura y Clausura con playoffs en una sola fila o usar dos filas con los totales por torneo. Para Gómez va una fila del Brasileirão 2026.

- **Conteos totales** (no por 90): `partidos`, `minutos`, `entradas`, `intercepciones`, `recuperaciones`, `despejes`, `aereos_ganados`, `pases_completados`, `largos_acertados`.
- **Intentos:** `aereos_intentos`, `pases_intentos`, `largos_intentos`. Si la fuente solo muestra el porcentaje, va en `*_pct_fuente`. Para unir segmentos, el script deriva los intentos de ese porcentaje y lo marca como estimado.
- **Celda vacía = dato faltante.** Nunca poner 0 si el dato no está. Si una métrica falta en un segmento, su total queda faltante y la métrica sale del radar con aviso.
- Completar `url_fuente` y `fecha_consulta` (AAAA-MM-DD).

Controles de cobertura:
- **Di Lollo:** 30 PJ / 2682 min, obligatorio. Si no coincide, el script se detiene.
- **Gómez:** 31 PJ / 2683 min, solo referencia. Si no coincide, avisa.

## Regenerar la versión por torneos de FootyMetrics (PowerShell)

```powershell
cd C:\Users\emanu\prj\pepinalytics\Lautaro_Di_Lollo
python -m venv .venv                      # solo la primera vez
.\.venv\Scripts\python -m pip install -r requirements.txt   # solo la primera vez
.\.venv\Scripts\python src\radar_di_lollo_gomez.py
```

Salidas:
- `data/processed/contexto_di_lollo_gomez.csv` contiene club, torneo, segmentos, partidos, minutos, enlaces de fuente, fecha y estado de cobertura.
- `data/processed/comparacion_di_lollo_gomez.csv`: cada métrica con su unidad, el valor de cada jugador y el cálculo que lo respalda (por ejemplo, `42 / 2682 min × 90`).
- `reports/radar_di_lollo_gomez.png`

Pruebas, con datos sintéticos:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```

## Importar exportaciones de Soccer Data

Guardá las respuestas JSON completas del [endpoint de temporada](https://soccer-data.co/docs/reference/players/stats). Usá `stage=all` para incluir los playoffs y filtrá por las temporadas 2026 de [Liga Profesional](https://soccer-data.co/competitions/liga-profesional-de-futbol) y [Brasileirão](https://soccer-data.co/competitions/brasileirao-serie-a). Con la clave disponible en `SOCCER_DATA_KEY`, este bloque busca los IDs y descarga los totales.

```powershell
$base = 'https://api.soccer-data.co/v1'
$headers = @{ 'X-Api-Key' = $env:SOCCER_DATA_KEY }
foreach ($nombre in 'Di Lollo', 'Gustavo Gomez') {
    $busqueda = [uri]::EscapeDataString($nombre)
    (Invoke-RestMethod "$base/players?search=$busqueda" -Headers $headers).data |
        Select-Object id, name, @{Name='club'; Expression={$_.current_team.name}}
}
$idDiLollo = Read-Host 'ID de Lautaro Di Lollo (Boca Juniors)'
$idGomez = Read-Host 'ID de Gustavo Gómez (Palmeiras)'
Invoke-RestMethod "$base/players/$idDiLollo/stats?season_id=season_28la8gkurnwg&competition_id=competition_frofi5nf6e1m&stage=all" -Headers $headers |
    ConvertTo-Json -Depth 20 | Set-Content .\data\raw\di_lollo_soccer_data.json -Encoding utf8
Invoke-RestMethod "$base/players/$idGomez/stats?season_id=season_5sr15dp47toj&competition_id=competition_klu1liq5o3vd&stage=all" -Headers $headers |
    ConvertTo-Json -Depth 20 | Set-Content .\data\raw\gomez_soccer_data.json -Encoding utf8
```

Con los dos archivos ya descargados, el importador funciona sin conexión. Usá la fecha de descarga en `--fecha-consulta`.

```powershell
.\.venv\Scripts\python.exe .\src\importar_soccer_data.py --di-lollo .\data\raw\di_lollo_soccer_data.json --gomez .\data\raw\gomez_soccer_data.json --fecha-consulta (Get-Date -Format yyyy-MM-dd)
if ($LASTEXITCODE -eq 0) {
    .\.venv\Scripts\python.exe .\src\radar_di_lollo_gomez.py --csv .\data\raw\centrales_soccer_data.csv --salida-tablas .\data\processed\soccer-data --salida-png .\reports\radar_soccer_data.png
}
```

El endpoint de temporada da entradas, intercepciones, aéreos ganados y pases. Las recuperaciones, los despejes y los pases largos se pueden completar en el CSV a partir de los [datos por partido](https://soccer-data.co/docs/reference/matches/player-stats), con los mismos partidos y minutos. El porcentaje aéreo se toma de la respuesta de temporada cuando está informado.

## Método

- **Por 90:** acciones totales / minutos totales × 90. Si Apertura y Clausura vienen en filas propias, se suman las acciones y los minutos de ambas.
- **Porcentajes:** aciertos totales / intentos totales.
- **Escalas comunes para ambos:** conteos de 0 al máximo de los dos +20%, redondeado; porcentajes de 0 a 100.
- Son ligas distintas: el radar lo advierte.
