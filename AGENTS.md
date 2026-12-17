# Análisis de centrales para Boca Juniors

El objetivo es identificar centrales que puedan cubrir el rol de Lautaro Di Lollo en Boca. Gustavo Gómez sirve como referencia adicional. El radar compara sus perfiles y la dispersión ubica a centrales de la LPF y el Brasileirão frente a ambos en aéreos ganados por 90 y pases largos acertados por 90.

Para la lista de refuerzos, buscá jugadores con nacionalidad sudamericana y excluí la nacionalidad brasileña, también cuando figure junto con otra. El criterio se aplica al jugador, por lo que las dos ligas siguen siendo fuentes de candidatos.

La pieza «¿Quién reemplaza a Di Lollo?» usa otra fuente: el CSV de SofaScore copiado en `data/origen/` desde `football-scouting-database`, que es de solo lectura. Para esa pieza, la regla de Pctile del punto 3 no aplica. Se usan los valores del CSV tal como vienen, sin modificar la copia. La única excepción es el valor por 90 de los compañeros, que se calcula como total ÷ minutos × 90 y se aclara en el gráfico. La lista de candidatos ya viene filtrada por nacionalidad desde el proyecto de origen.

1. Al empezar, leé la sección [Estado del README](README.md#estado) para retomar el trabajo desde los archivos reales y el próximo paso registrado.
2. Usá `.venv` para ejecutar el proyecto en PowerShell. Si necesitás LanusStats, el apartado de entorno del README indica el intérprete compatible.
3. Para cada comparación, usá la misma fuente, ventana y unidades en el grupo y sus referencias. Anotá el corte, los minutos y el enlace de origen. Usá las tasas publicadas por Pctile tal como aparecen en las fichas y dejá los datos faltantes sin valor.
4. Ejecutá el comando que genera la entrega y comprobá sus salidas. Para cambios de código, corré `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.
5. Al terminar, actualizá Estado del README con lo que quedó hecho, las rutas de entrada y salida, el comando para reproducirlo y el próximo paso. Si falta un dato, indicá exactamente qué falta y dónde buscarlo.
