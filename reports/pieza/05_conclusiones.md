# Conclusiones de «¿Quién reemplaza a Di Lollo?»

Empecé este trabajo pensando que iba a ser relativamente sencillo: juntar los datos, armar un ranking y elegir un central para Boca. Terminé encontrándome con muchas limitaciones: la disponibilidad y la calidad de los datos, trabajar con una sola temporada, los jugadores con pocos minutos y la subjetividad de los pesos del ranking.

Acá cuento a qué conclusiones llegué y hasta dónde se puede confiar en ellas.

> **Cómo leer las comparaciones:** cada percentil está calculado **dentro de la liga local de cada jugador**, sin copas ni torneos internacionales. Cuando digo que alguien «supera a Di Lollo», quiero decir que tiene un percentil más alto en su liga que el de Di Lollo en la LPF. Su valor bruto puede ser más bajo. En errores y en «regateado», un percentil más alto también es mejor, porque esas métricas están invertidas.
>
> **Fuente de las cifras:** `data/origen/candidatos_di_lollo_graficos.csv`. Las decisiones y justificaciones están en `config/seleccion.toml`.

---

## 1. El objetivo

**«Tiene que ser el central titular de Boca».** Con esa idea descarté buscar un suplente. Quería a alguien que pudiera arrancar.

**Qué da hoy Di Lollo, según los datos** (Boca, LPF, 22 años, 189 cm, diestro, 2682 min, score 71,1):

- **Juego aéreo de élite:** gana 3,83 aéreos por 90 (percentil 95) y el 72,2 % de los que disputa (percentil 98).
- **Salida limpia:** acierta el 88,2 % de sus pases (percentil 96) y da 5,7 pases buenos al último tercio por 90 (percentil 93).
- **Otros puntos altos:** 2,05 entradas por 90 (percentil 85), 0 errores que terminan en tiro o gol (percentil 82) y 0,10 goles por 90 (percentil 90).

**Dónde está flojo:**

- Despejes: 5,0 por 90 (percentil 17).
- Intercepciones: 0,91 por 90 (percentil 11).
- Veces que lo regatean: 0,57 por 90 (percentil 25, o sea que lo pasan más que a la mayoría).
- Duelos en el piso: gana el 61,6 % (percentil 52, en la mitad).

**En el ranking:** de los 143 candidatos con score, **6 superan a Di Lollo** (71,1): Barrionuevo, Álvarez, Pereira, Clever Ferreira, Capasso y Porozo.

**Mi lectura:** Boca necesita un central de experiencia, independientemente de lo que pase con Di Lollo. Si se queda, para que le pelee el puesto. Si lo venden, para reemplazarlo.

Cuando digo experiencia hablo de jerarquía, no solo de edad: un central de 30 o más, que haya jugado en su selección y tenga la carrera hecha, como Gustavo Gómez o Davinson Sánchez. Un jugador de 33 años de la Liga MX que nunca jugó en su selección no me resuelve eso.

Además, por sus números, Di Lollo no es un jugador fácil de reemplazar: en el juego aéreo y en la salida está entre los mejores de la liga.

---

## 1b. Alternativas en Europa

Imágenes: `03b_europa_tabla.png` y `03b_europa_dispersion.png`.

**Cómo leer el score:** cada central se compara solo con los centrales de **su** liga. Ese resultado, de 0 a 100, se multiplica después por un coeficiente de liga. El coeficiente es una escala propia del proyecto de origen, que va de Perú (0,65) a la Premier (1,00), con las ligas ordenadas según el rating promedio de liga de Opta Power Rankings. Por eso un 60 en la Serie A no es lo mismo que un 60 en Perú: 60 × 0,90 = 54 contra 60 × 0,65 = 39.

**Quiénes entran:** 28 centrales de ligas europeas.

- 16 son candidatos, 11 están excluidos por scouting (todos zurdos) y 1 está en seguimiento.
- No hay jugadores de la Ligue 1 en el CSV.
- 7 juegan hoy en un club distinto del de sus métricas. Por ejemplo, Bueno figura en Club América, pero sus métricas son de Wolverhampton.

**Lo que muestran los datos:**

- **Ningún candidato europeo supera el score de Di Lollo** (71,1). El mejor es Yerry Mina, puesto 22 con 64,8, seguido por Troilo (62,8) y Maripán (59,7).
- **El único por encima de Di Lollo es Nehuén Pérez**, con 75,3 y puesto equivalente 2\*. Está en seguimiento porque jugó 373 min en su liga principal (545 en total), una muestra muy chica.
- **En aéreos ganados por 90, Di Lollo (3,83) supera a los 28.** El más cerca es Valentini (3,39), que está excluido por zurdo.
- **En pases largos precisos por 90**, solo dos superan a Di Lollo (3,22), y los dos con pocos minutos:
  - Boselli: 3,62 en 522 min;
  - Giménez: 3,36 en 1177 min.
- Los promedios de los 28 son 2,26 pases largos y 2,09 aéreos por 90.

**Mi lectura:** ninguno de Europa pasó a mi selección. Ningún candidato llega al score de Di Lollo, y con 373 minutos de liga no puedo sacar una conclusión sobre Nehuén Pérez.

---

## 2. Los 8 elegidos

Los 8 superan a Di Lollo en **despejes e intercepciones**, justo sus dos puntos más bajos. Ninguno lo supera en **% de aéreos ganados** ni en **pases al último tercio**. El único que lo supera en **% de pases acertados** es Porozo.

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

**Es uno de los que me interesan.** Es el que más minutos jugó de los elegidos (3100), así que su muestra es la más sólida. Mide 1,80 m, poco para el puesto, pero para mí es una excepción porque juega realmente bien. No soy el único que lo ve: lo quieren Boca y River.

- **Lo supera en** despejes (pct 70), intercepciones (88), tiros bloqueados (93), pases largos acertados por 90 (4,41; pct 84) y % de pases largos (49,8 %; pct 83).
- **Queda parejo en** aéreos ganados por 90 (3,60; pct 92) y % de pases (87,9 %; pct 95).
- **Queda abajo en:**
  - % de aéreos: 56,4 %, pct 27 contra 98. Es la diferencia más grande.
  - Regateado: pct 13.
  - Duelos en el piso: pct 38.

### Federico Pereira: Toluca

**Es una opción posible.** Los números son muy buenos, pero la muestra es corta: 1395 min en su liga principal.

- **Lo supera en:**
  - aéreos ganados por 90 (4,00; pct 98);
  - despejes (94), intercepciones (91) y bloqueos (98);
  - regateado (50);
  - pases largos por 90 (5,23; pct 91) y % de pases largos (62,8 %; pct 94).
- **Queda abajo en** pases al último tercio (pct 57 contra 93) y goles (0 goles; pct 32).
- **A tener en cuenta:** su nacionalidad no está verificada (`wikidata_without_citizenship`). Jugó 2 competiciones, pero las métricas son solo de la principal.

### Clever Ferreira: Atlético Tucumán

Mi comentario al elegirlo: «Termino 11 en su zona». Lo mantuve entre los 8 porque ya jugó en la selección de Paraguay.

- **Lo supera en:**
  - aéreos ganados por 90 (4,40; pct 98);
  - despejes (87), intercepciones (72) y bloqueos (66, casi igual);
  - duelos en el piso (67,5 %; pct 81) y regateado (63);
  - goles (0,135 por 90; pct 97).
- **Queda abajo en** % de pases (67,5 %; pct 7), % de pases largos (31,6 %; pct 11) y entradas (pct 31).
- **Errores:** tiene 3 que terminaron en tiro o gol, 2 de ellos en gol (pct 6).
- **A tener en cuenta:** su nacionalidad no está verificada. En el CSV el contrato figura con vencimiento el 31/12/2026, pero está desactualizado: a principios de diciembre, Atlético Tucumán anunció que compró el 50 % del pase y que Ferreira firmó hasta el 31/12/2029.

### Jackson Porozo: Tijuana

Es el único elegido que supera a Di Lollo en % de pases (92,2 %; pct 98) y el más alto de los 8 (192 cm).

- **También lo supera en:**
  - despejes (87) e intercepciones (54);
  - duelos en el piso (70 %; pct 94);
  - regateado (no lo regatearon nunca: 0,00 por 90; pct 98);
  - % de pases largos (pct 87).
- **Queda abajo en** pases largos por 90 (1,31; pct 6) y pases al último tercio (1,44; pct 2). Pasa seguro, pero casi no progresa.
- **A tener en cuenta:** jugó 1440 min en su liga principal. Su fecha de nacimiento está en conflicto (Wikidata dice 2000-08-04).

### Kevin Jappert: Barracas Central

Es el elegido más completo en defensa 1v1. Tiene la misma edad (22) y la misma altura (189) que Di Lollo.

- **Lo supera en** intercepciones (pct 96), entradas (93), duelos en el piso (70,3 %; pct 91), regateado (85), despejes (51) y bloqueos (82).
- **Queda abajo en:**
  - aéreos ganados por 90 (2,59; pct 51);
  - % de pases (71,7 %; pct 16);
  - % de pases largos (30,7 %; pct 10).
- **A tener en cuenta:** su nacionalidad no está verificada. Según el CSV, el contrato vence el 31/12/2026.

### Nahuel Ferraresi: Botafogo

**Es otro de los que me interesan.** Con 28 años es el más grande de los 8, y sus 2477 min son una buena muestra. También juega en la selección de Venezuela.

- **Lo supera en** despejes (80), intercepciones (70), bloqueos (74), entradas (2,54 por 90; pct 96), duelos en el piso (63), pases largos por 90 (68) y % de pases largos (64).
- **Queda abajo en** regateado (0,80 por 90; pct 8), % de pases (pct 46) y errores (pct 26).
- **El caso del último tercio:** en valor bruto da *más* pases buenos al último tercio que Di Lollo (6,72 contra 5,71 por 90). En el percentil de su liga queda abajo (79 contra 93).
- **A tener en cuenta:** su nacionalidad no está verificada (`sofascore_only`). En el CSV el contrato figura con vencimiento el 31/12/2026, que era el final del préstamo. En agosto, Botafogo anunció la compra y un contrato hasta fines de 2029. Después el club descendió a la Serie B, y no sé si Ferraresi tiene alguna cláusula de salida por eso.

### Santiago Núñez: Estudiantes de La Plata

**También me interesa**, sobre todo por cómo defiende el área, que es donde Di Lollo tiene sus números más bajos.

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
- **A tener en cuenta:** jugó 1188 min, el menor número entre los elegidos, y hoy está en otro club.

### Con quiénes me quedo

Me interesan **Álvarez, Núñez y Ferraresi**, y posiblemente **Pereira**.

- **Álvarez** es el que más jugó y está casi parejo con Di Lollo en aéreos ganados por 90 y en precisión de pase. Queda lejos en la eficacia por arriba, y también lo regatean seguido.
- **Núñez** aporta en despejes y bloqueos, dentro de la misma liga que Di Lollo. Su muestra tampoco es larga (1573 min).
- **Ferraresi** suma entradas, pases largos y llegada al último tercio. La duda está en el mano a mano, donde tiene el percentil más bajo de los cuatro (8).
- **Pereira** tiene de los mejores percentiles del grupo, pero necesitaría verlo con más minutos.

Ninguno de los cuatro es el central de jerarquía que describí al principio: tienen entre 26 y 28 años. El que más se acerca es Ferraresi, por su recorrido en la selección. Los elijo por lo que muestran sus números y, en el caso de Álvarez, también por cómo juega.

---

## 3. Los descartados del top 15

Estas justificaciones son mías y están copiadas tal cual de `seleccion.toml`.

| # | Jugador | Club | Score | Justificación |
|---|---|---|---|---|
| 1 | Alan Barrionuevo | Tigre | 77,8 | «Termino 10mo en su zona» |
| 5 | Manuel Capasso | Atlas | 72,3 | «30 años, no rindio en Argentina» |
| 7 | Anderson Angulo | Deportes Tolima | 70,2 | «30 años, juega en Colombia» |
| 9 | Jermein Peña | Junior | 69,9 | «Liga de Colombia, no destaca» |
| 12 | Danilo Arboleda | San Lorenzo | 68,7 | «31, en San Lorenzo, paso previo por Banfield, no destaca» |
| 13 | Stiven Barreiro | Millonarios | 68,0 | «32 años, en Colombia» |
| 15 | Facundo Almada | Puebla | 67,1 | «En Rosario Central no destaco, mide 1,80mts» |

Son decisiones mías, no del ranking, y los datos no siempre las acompañan:

- **Barrionuevo** es el número 1 del ranking (77,8). Supera a Di Lollo en 7 de 14 métricas, entre ellas % de aéreos (74,4 %; pct 99,5) y % de pases largos (pct 87). Por los números podría estar entre los elegidos. Lo dejo afuera porque no me imagino a Boca reemplazando a Di Lollo con el 2 de Tigre: la presión sobre el jugador y sobre quien lo trajera sería enorme.
- **Peña** es el que más métricas le gana a Di Lollo: 8 de 14. Entre ellas están pases largos (6,18 por 90; pct 99) y pases al último tercio (7,5 por 90; pct 97). Queda muy abajo en aéreos (0,86 por 90; pct 23).
- **Almada** mide 1,80 m, igual que Álvarez, así que la altura sola no explica el descarte. En Rosario Central no rindió y tampoco le veo la jerarquía para Boca.
- **Martínez Quarta** también estaba en el top (puesto 7). Se lo excluyó en el proyecto de origen: «es de River».

---

## 4. Gustavo Gómez: la mención

**«Por el común de la gente es el ideal; es el nombre que siempre suena»**. No apareció en el top, pero me pareció que había que mirarlo igual.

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

**Mi lectura:** Gómez es justo el perfil de jerarquía que creo que necesita Boca. Si me guiara solo por este ranking, lo descartaría. Para mí, eso habla más de lo que el score no mide que del jugador.

---

## 5. Las limitaciones que encontré

### Disponibilidad y calidad de los datos

- **Uruguayos sin score.** 8 candidatos de la liga uruguaya no tienen score: les faltan intercepciones, entradas, % de duelos en el piso y errores, así que su cobertura es 0,75 y el mínimo es 0,8. Por eso el ranking es de 143 sobre 151.
- **Datos personales a verificar:**
  - nacionalidad no verificada: Pereira, Clever Ferreira y Jappert (`wikidata_without_citizenship`), y Ferraresi (`sofascore_only`);
  - fecha de nacimiento en conflicto: Porozo y Angulo;
  - Mosquera tiene un club actual distinto del de sus métricas.
- **Compañeros de Boca.** Sus valores por 90 se calcularon como total ÷ minutos × 90. Dos de los cuatro superan los 900 minutos. Costa jugó 1650 y Pellegrino, 923. Herrera sumó 802 y Figal, 630.

### Una sola temporada y solo la liga local

- **Una temporada por jugador.** No puedo saber si un central rinde siempre así o si tuvo un buen año.
- **Solo liga local.** Cada métrica sale de la liga principal del jugador, sin copas ni torneos internacionales. Varios jugaron 2 competiciones y solo se usa la principal: Pereira, Porozo, Mosquera, Capasso, Barreiro y Almada.
- **Ligas distintas.** Los percentiles son dentro de cada liga, y el score ajusta por un coeficiente de liga:
  - LPF ×0,81;
  - Liga MX ×0,75;
  - Colombia ×0,74;
  - Brasileirão ×0,83.

  Un percentil 90 en Liga MX y uno en la LPF no son el mismo nivel de rival.

### Pocos minutos

- Mosquera tiene 1188, Pereira 1395 y Porozo 1440. Con muestras chicas, los percentiles se mueven más.
- **Errores** es una métrica de eventos raros y pesa 1 sobre 24. Con 0 errores, Di Lollo queda en el percentil 81,8 de la LPF. Con ese mismo registro, el percentil varía según la liga. En el CSV va de 61,0 en Colombia a 92,6 en el Brasileirão. Uno o dos errores alcanzan para bajar mucho el percentil.

### Los pesos del ranking son subjetivos

Cuánto vale cada métrica lo decidí yo. Para ver cuánto influía, recalculé el ranking 1.000 veces variando los pesos. El orden general cambió poco (mediana de Spearman de 0,935), pero Barrionuevo, Álvarez y Pereira volvieron a compartir el podio solo en el 21,2 % de las simulaciones.

---

## 6. Lo que aprendí

Este fue un ejercicio de scouting hecho exclusivamente con datos, y me dejó algunas enseñanzas:

1. **Conseguir datos comparables es buena parte del trabajo.** Antes de comparar a dos centrales hay que saber de qué liga vienen, cuántos minutos jugaron y qué métricas les faltan.
2. **Un ranking depende de las decisiones de quien lo arma.** El score parece objetivo, pero los pesos los puse yo. Después también descarté yo al número 1.
3. **El puesto solo no dice mucho.** Ferraresi da más pases al último tercio que Di Lollo y aun así queda abajo en el percentil. Sin la liga y los minutos al lado, es fácil leer mal un número.
4. **Hay cosas importantes que no medí.** Arranqué diciendo que Boca necesita un central de experiencia, y ninguna de las 14 métricas mide la jerarquía, la selección o la carrera de un jugador. Tampoco miden lo que pesa la camiseta de Boca. Por eso Gómez queda 68.º y Barrionuevo, primero.

Los datos me sirvieron para pasar de 151 candidatos a cuatro nombres que me interesan: Álvarez, Núñez, Ferraresi y posiblemente Pereira. Es una lista para seguir mirando. Para recomendar a uno como titular de Boca, con esto no me alcanza.
