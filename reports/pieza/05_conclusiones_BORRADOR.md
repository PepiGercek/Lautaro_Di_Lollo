# ⚠️ BORRADOR — Conclusiones de «¿Quién reemplaza a Di Lollo?»

> **BORRADOR para que lo reescribas vos.** Las cifras salen solo de `data/origen/candidatos_di_lollo_graficos.csv`. Las decisiones y justificaciones salen de `config/seleccion.toml` y están copiadas tal cual. No hay opiniones agregadas: donde dice «[completar]», falta tu lectura.
>
> **Cómo leer las comparaciones:** cada percentil está calculado **dentro de la liga local de cada jugador**. No incluye copas ni torneos internacionales. «Supera a Di Lollo» quiere decir que tiene un percentil más alto en su liga que el de Di Lollo en la LPF. No quiere decir que tenga un valor bruto más alto. En errores y en «regateado», más alto también es mejor, porque esas métricas están invertidas.

---

## 1. El objetivo

**«Tiene que ser el central titular de Boca».** Por eso el criterio no es encontrar un suplente. Buscamos a alguien que pueda arrancar.

**Qué da hoy Di Lollo, según los datos** (Boca, LPF, 22 años, 189 cm, diestro, 2682 min, score 71,1):

- **Juego aéreo de élite:** gana 3,83 aéreos por 90 (percentil 95) y gana el 72,2 % (percentil 98).
- **Salida limpia:** acierta el 88,2 % de sus pases (percentil 96) y da 5,7 pases buenos al último tercio por 90 (percentil 93).
- **Otros puntos altos:** 2,05 entradas por 90 (percentil 85), 0 errores que terminan en tiro o gol (percentil 82) y 0,10 goles por 90 (percentil 90).

**Dónde está flojo:**

- Despejes: 5,0 por 90 (percentil 17).
- Intercepciones: 0,91 por 90 (percentil 11).
- Veces que lo regatean: 0,57 por 90 (percentil 25, o sea que lo pasan más que a la mayoría).
- Duelos en el piso: gana el 61,6 % (percentil 52, en la mitad).

**En el ranking:** de los 143 candidatos con score, **6 superan a Di Lollo** (71,1): Barrionuevo, Álvarez, Pereira, Clever Ferreira, Capasso y Porozo.

[completar: tu lectura de por qué suena su salida y qué perfil necesita Boca]

---

## 1b. Alternativas en Europa

Esta sección va entre la lista y la selección. Las imágenes son `03b_europa_tabla.png` y `03b_europa_dispersion.png`.

**Cómo leer el score:** cada central se compara solo con los centrales de **su** liga. Ese resultado, de 0 a 100, se multiplica después por un coeficiente de liga. El coeficiente es una escala propia del proyecto de origen, que va de Perú (0,65) a la Premier (1,00), con las ligas ordenadas según el rating promedio de liga de Opta Power Rankings. Por eso un 60 en la Serie A no es lo mismo que un 60 en Perú: 60 × 0,90 = 54 contra 60 × 0,65 = 39.

**Quiénes entran:** 28 centrales de ligas europeas.

- 16 son candidatos, 11 están excluidos por scouting (todos zurdos) y 1 está en seguimiento.
- No hay jugadores de la Ligue 1 en el CSV.
- 7 juegan hoy en un club distinto del de sus métricas. Por ejemplo, Bueno figura en Club América pero sus métricas son de Wolverhampton.

**Lo que muestran los datos:**

- **Ningún candidato europeo supera el score de Di Lollo** (71,1). El mejor es Yerry Mina, puesto 22 con 64,8, seguido por Troilo (62,8) y Maripán (59,7).
- **El único por encima de Di Lollo es Nehuén Pérez**, con 75,3 y puesto equivalente 2\*. Está en seguimiento: jugó 373 min en su liga principal (545 en total), así que es una muestra muy chica.
- **En aéreos ganados por 90, Di Lollo (3,83) supera a los 28.** El más cerca es Valentini (3,39), que está excluido por zurdo.
- **En pases largos precisos por 90**, solo dos superan a Di Lollo (3,22), y los dos con pocos minutos:
  - Boselli: 3,62 en 522 min;
  - Giménez: 3,36 en 1177 min.
- Los promedios de los 28 son 2,26 pases largos y 2,09 aéreos por 90.

[completar: si alguno de Europa te interesa para la selección, o por qué no]

---

## 2. Los 8 elegidos

Los 8 lo superan en **despejes e intercepciones**, justo sus dos puntos más bajos. Ninguno lo supera en **% de aéreos ganados** ni en **pases al último tercio**. El único que lo supera en **% de pases acertados** es Porozo.

| # | Jugador | Club (liga) | Edad | Alt. | Min. | Score | Supera a DL en |
|---|---|---|---|---|---|---|---|
| 2 | Francisco Álvarez | Argentinos Juniors (LPF) | 26 | 180 | 3100 | 74,8 | 5 de 14 |
| 3 | Federico Pereira | Toluca (Liga MX) | 26 | 187 | 1395 | 74,8 | 7 de 14 |
| 4 | Clever Ferreira | Atlético Tucumán (LPF) | 23 | 184 | 2003 | 73,1 | 7 de 14 |
| 6 | Jackson Porozo | Tijuana (Liga MX) | 26 | 192 | 1440 | 71,6 | 6 de 14 |
| 8 | Kevin Jappert | Barracas Central (LPF) | 22 | 189 | 1528 | 70,1 | 6 de 14 |
| 10 | Nahuel Ferraresi | Botafogo (Brasileirão) | 28 | 188 | 2477 | 69,1 | 7 de 14 |
| 11 | Santiago Núñez | Estudiantes LP (LPF) | 26 | 187 | 1573 | 69,0 | 7 de 14 |
| 14 | Moisés Mosquera | Sporting KC* (Liga MX) | 25 | 188 | 1188 | 67,8 | 5 de 14 |

\* Hoy está en Sporting Kansas City, pero sus métricas son de la Liga MX.

### Francisco Álvarez: Argentinos Juniors

- **Lo supera en** despejes (pct 70), intercepciones (88), tiros bloqueados (93), pases largos acertados por 90 (4,41; pct 84) y % de pases largos (49,8 %; pct 83).
- **Queda abajo en:**
  - % de aéreos: 56,4 %, pct 27 contra 98. Es la diferencia más grande.
  - Regateado: pct 13.
  - Duelos en el piso: pct 38.
- **Queda parejo en** aéreos ganados por 90 (3,60; pct 92) y % de pases (87,9 %; pct 95).
- Es el que más minutos jugó de los elegidos (3100). Mide 1,80 m.

### Federico Pereira: Toluca

- **Lo supera en:**
  - aéreos ganados por 90 (4,00; pct 98);
  - despejes (94), intercepciones (91) y bloqueos (98);
  - regateado (50);
  - pases largos por 90 (5,23; pct 91) y % de pases largos (62,8 %; pct 94).
- **Queda abajo en** pases al último tercio (pct 57 contra 93) y goles (0 goles; pct 32).
- ⚠️ Jugó 1395 min en su liga principal y tiene nacionalidad no verificada (`wikidata_without_citizenship`). Jugó 2 competiciones, pero las métricas son solo de la principal.

### Clever Ferreira: Atlético Tucumán

- Comentario del autor: «Termino 11 en su zona».
- **Lo supera en:**
  - aéreos ganados por 90 (4,40; pct 98);
  - despejes (87), intercepciones (72) y bloqueos (66, casi igual);
  - duelos en el piso (67,5 %; pct 81) y regateado (63);
  - goles (0,135 por 90; pct 97).
- **Queda abajo en** % de pases (67,5 %; pct 7), % de pases largos (31,6 %; pct 11) y entradas (pct 31).
- **Errores:** tiene 3 errores que terminaron en tiro o gol, 2 de ellos en gol (pct 6).
- ⚠️ Nacionalidad no verificada. Según el CSV, el contrato vence el 31/12/2026.

### Jackson Porozo: Tijuana

- **Es el único elegido que supera a Di Lollo en % de pases** (92,2 %; pct 98).
- **También lo supera en:**
  - despejes (87) e intercepciones (54);
  - duelos en el piso (70 %; pct 94);
  - regateado (no lo regatearon nunca: 0,00 por 90; pct 98);
  - % de pases largos (pct 87).
- **Queda abajo en** pases largos por 90 (1,31; pct 6) y pases al último tercio (1,44; pct 2): pasa seguro, pero casi no progresa.
- Es el más alto de los elegidos (192 cm).
- ⚠️ Jugó 1440 min en su liga principal. Su fecha de nacimiento está en conflicto (Wikidata dice 2000-08-04).

### Kevin Jappert: Barracas Central

- **Lo supera en** intercepciones (pct 96), entradas (93), duelos en el piso (70,3 %; pct 91), regateado (85), despejes (51) y bloqueos (82). Es el elegido más completo en defensa 1v1.
- **Queda abajo en:**
  - aéreos ganados por 90 (2,59; pct 51);
  - % de pases (71,7 %; pct 16);
  - % de pases largos (30,7 %; pct 10).
- Tiene la misma edad (22) y la misma altura (189) que Di Lollo.
- ⚠️ Nacionalidad no verificada. Según el CSV, el contrato vence el 31/12/2026.

### Nahuel Ferraresi: Botafogo

- **Lo supera en** despejes (80), intercepciones (70), bloqueos (74), entradas (2,54 por 90; pct 96), duelos en el piso (63), pases largos por 90 (68) y % de pases largos (64).
- **Queda abajo en** regateado (0,80 por 90; pct 8), % de pases (pct 46) y errores (pct 26).
- **Ojo con el último tercio:** en valor bruto da *más* pases buenos al último tercio que Di Lollo (6,72 contra 5,71 por 90). En el percentil de su liga queda abajo (79 contra 93).
- ⚠️ Nacionalidad no verificada (`sofascore_only`). Según el CSV, el contrato vence el 31/12/2026.

### Santiago Núñez: Estudiantes de La Plata

- **Lo supera en** despejes (8,01 por 90; pct 89), intercepciones (56), bloqueos (92), duelos en el piso (58), regateado (65) y pases largos (pct 63 y 66).
- **Queda abajo en:**
  - pases al último tercio (2,86; pct 41);
  - errores (2 que terminaron en tiro o gol; pct 7);
  - % de aéreos (pct 65).

### Moisés Mosquera: Sporting KC (métricas de la Liga MX)

- **Lo supera en** intercepciones (2,27; pct 89), despejes (69), regateado (57), pases largos por 90 (76) y % de pases largos (68,0 %; pct 98).
- **Queda abajo en:**
  - entradas (0,91; pct 15) y bloqueos (0; pct 15);
  - duelos en el piso (51 %; pct 21);
  - pases al último tercio (1,82; pct 21).
- ⚠️ Jugó 1188 min, el menor número entre los elegidos. Hoy juega en otro club.

[completar: tu orden de preferencia y por qué]

---

## 3. Los descartados del top 15

Las justificaciones son del autor y están copiadas tal cual de `seleccion.toml`.

| # | Jugador | Club | Score | Justificación |
|---|---|---|---|---|
| 1 | Alan Barrionuevo | Tigre | 77,8 | «Termino 10mo en su zona» |
| 5 | Manuel Capasso | Atlas | 72,3 | «30 años, no rindio en Argentina» |
| 7 | Anderson Angulo | Deportes Tolima | 70,2 | «30 años, juega en Colombia» |
| 9 | Jermein Peña | Junior | 69,9 | «Liga de Colombia, no destaca» |
| 12 | Danilo Arboleda | San Lorenzo | 68,7 | «31, en San Lorenzo, paso previo por Banfield, no destaca» |
| 13 | Stiven Barreiro | Millonarios | 68,0 | «32 años, en Colombia» |
| 15 | Facundo Almada | Puebla | 67,1 | «En Rosario Central no destaco, mide 1,80mts» |

Algunos datos para contrastar con la decisión:

- **Barrionuevo** es el número 1 del ranking (77,8). Supera a Di Lollo en 7 de 14 métricas, entre ellas % de aéreos (74,4 %; pct 99,5) y % de pases largos (pct 87).
- **Peña** es el que más métricas le gana a Di Lollo: 8 de 14. Entre ellas están pases largos (6,18 por 90; pct 99) y pases al último tercio (7,5 por 90; pct 97). Queda muy abajo en aéreos (0,86 por 90; pct 23).
- **Martínez Quarta** también estaba en el top (puesto 7). Se lo excluyó en el proyecto de origen: «es de River».

[completar: si querés reforzar alguna justificación]

---

## 4. Gustavo Gómez: la mención

**«Por el común de la gente es el ideal; es el nombre que siempre suena»**. Por más que no haya aparecido en el top, es el nombre que siempre suena.

**Lo que dicen los datos** (Palmeiras, Brasileirão, 33 años, 185 cm, 2683 min):

- Queda **68.º de 143** en el ranking, con score 40,3.
- **Supera a Di Lollo en 4 de 14:**
  - despejes (pct 32);
  - intercepciones (pct 49);
  - regateado (pct 82);
  - errores (0 errores; pct 93).
- **Lo más bajo:**
  - duelos en el piso (46,3 %; pct 15);
  - pases largos por 90 (1,85; pct 21);
  - pases al último tercio (2,55; pct 17).
- **Puntos buenos:** aéreos ganados por 90 (2,78; pct 85) y goles (0,134 por 90; pct 89).

**Lo que este análisis no mide:** las métricas son solo del Brasileirão. No entran la Libertadores ni otras copas, ni tampoco la experiencia, el liderazgo o los títulos.

[completar: tu cierre sobre Gómez]

---

## 5. Advertencias de los datos

- **Solo liga local.** Cada métrica sale de la liga principal del jugador. No hay copas ni torneos internacionales. Varios jugadores jugaron 2 competiciones y solo se usa la principal: Pereira, Porozo, Mosquera, Capasso, Barreiro y Almada.
- **Ligas distintas.** Los percentiles son dentro de cada liga, y el score ajusta por un coeficiente de liga:
  - LPF ×0,81;
  - Liga MX ×0,75;
  - Colombia ×0,74;
  - Brasileirão ×0,83.

  Un percentil 90 en Liga MX y uno en la LPF no son el mismo nivel de rival.
- **Uruguayos sin score.** 8 candidatos de la liga uruguaya no tienen score: les faltan intercepciones, entradas, % de duelos en el piso y errores, así que su cobertura es 0,75 y el mínimo es 0,8. Por eso el ranking es de 143 sobre 151.
- **Pocos minutos.** Mosquera tiene 1188, Pereira 1395 y Porozo 1440. Con muestras chicas, los percentiles se mueven más.
- **Datos personales a verificar:**
  - nacionalidad no verificada: Pereira, Clever Ferreira y Jappert (`wikidata_without_citizenship`), y Ferraresi (`sofascore_only`);
  - fecha de nacimiento en conflicto: Porozo y Angulo;
  - Mosquera tiene un club actual distinto del de sus métricas.
- **Errores** es una métrica de eventos raros y pesa 1 sobre 24. Con 0 errores, el percentil queda alrededor de 82 por el empate entre muchos jugadores. Uno o dos errores alcanzan para bajar mucho el percentil.
- **Compañeros de Boca:** sus valores por 90 se calcularon como total ÷ minutos × 90. Casi ninguno llega a los 900 minutos.
