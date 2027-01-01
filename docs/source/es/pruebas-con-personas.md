# Plan de pruebas con personas

> **Pendiente. No se ha hecho ninguna.** Los materiales están listos y las columnas de respuesta, vacías.

Materiales: `human-tests/materials/`. Se regeneran con `python3 human-tests/build_materials.py`. Las cuentas: `python3 human-tests/score.py archivo.csv`.

## 1. Antes de empezar

- **Consentimiento escrito**, datos anónimos y derecho a retirarse. Si participan menores o personas con pérdida auditiva, revisión ética.
- **Piloto** con 5 personas: corrige instrucciones y da la variación para calcular el número definitivo de participantes. Sus datos no cuentan.
- **Los criterios no se cambian** después de ver resultados. Son valores guía propuestos por el diseño, no umbrales demostrados.
- **Voces:** al menos dos personas graban los textos después de practicar. No se usa una voz sintética, porque probaría otra cosa.
- **Orden al azar** de las piezas para cada participante.
- **Dos evaluadores** que no ven la condición ni las notas del otro. Si coinciden en menos del 80 %, se aclaran las instrucciones y se evalúa de nuevo.
- Se publican **todos** los resultados, también los malos.

## 2. Orden

| Etapa | Pruebas | Por qué |
| --- | --- | --- |
| A. Sonidos | 1, 2 y 11 | Si falla un sonido, cambian formas: es lo más caro y va primero |
| B. Curso | 6 | Seis sesiones de 60 minutos |
| C. Comprender | 3, 4, 5 y 12 | Con quienes terminaron el curso |
| D. Producir | 7 y 10 | Con las mismas personas |
| E. Escritura | 8 y 9 | Grupo aparte o después, con dos horas de práctica |

Participantes orientativos: 20 en A, de al menos 5 familias de lenguas; 30 en B a D; 20 en E, 5 de ellos con dislexia diagnosticada. En A, si es posible, otras 5 que oigan mal los sonidos agudos, con sus resultados aparte: el límite de palabra depende de oír la *s*. El piloto puede cambiarlos.

## 3. Las doce pruebas

| # | Qué se prueba | Material | Medida | Se aprueba si | Si falla |
| --- | --- | --- | --- | --- | --- |
| 1 | Pronunciación espontánea | `01-pronunciacion.csv`, 31 palabras que cubren cada sonido dos veces | Sonidos que los evaluadores oyen como se esperaba | Cada sonido ≥ 90 % | 80 a 90 %: se admite la variante. Menos: se cambia el sonido |
| 2 | Reconocer palabras | `02a-parejas.csv`, 60 parejas delicadas y 60 de control; `02b-cortar-el-habla.csv`, 30 frases seguidas | Aciertos por pareja; límites bien puestos | Delicadas ≥ 95 % en silencio; límites ≥ 95 % y, con consonante repetida, no más de 5 puntos menos | Se cambia una forma de la pareja; para los límites, se estudia una pausa o separar las consonantes |
| 3 | Comprender oraciones | `03-comprension.csv`, 40 | 0, 1 o 2 puntos por oración | Media ≥ 85 % | Se revisa la regla o palabra que más falla |
| 4 | Comprender con ruido | `04-comprension-con-ruido.csv`, 3 listas de 20 con igual largo medio | Caída frente a la lista sin ruido, y la misma prueba en la lengua propia | La caída no supera en más de 10 puntos la de la lengua propia | Se alargan las palabras frecuentes que más se pierden |
| 5 | Ambigüedad percibida | `05-ambiguedad.csv`, 24 oraciones con varias estructuras posibles | Primer significado que entiende; otros que nota; seguridad | El primero es el oficial ≥ 85 % | Coma o {{W: closer}} obligatoria en esa construcción |
| 6 | Aprender la gramática | `06a-curso.md`, 93 palabras; `06b-juicios.csv`, 20 oraciones buenas y 20 malas | Aciertos al final y a la semana; horas usadas | ≥ 80 % al final y ≥ 70 % a la semana | Se simplifica la regla más fallada |
| 7 | Producción espontánea | `07-produccion.csv`, 10 situaciones, en parejas | Logro de 0 a 2 según el compañero; sílabas por segundo; reglas falladas | Logro ≥ 80 % | Se revisan las reglas que la gente no usa |
| 8 | Lectura | `08-lectura.csv`, 30 láminas con los signos | Errores por sílaba y tiempo, frente al mismo texto en letras latinas | ≤ 2 % de errores; en dislexia, no peor que en letras latinas | Se rediseñan los signos confundidos |
| 9 | Escritura | `09-escritura.csv`, dictado de 20 | Lo que otra persona lee bien; tiempo | ≥ 95 % de las sílabas | Se simplifican los trazos confundidos |
| 10 | Formar palabras | `10a`, interpretar 30 compuestos; `10b`, nombrar 20 conceptos | Aciertos; que otra persona entienda lo creado | ≥ 70 % en `10a` y ≥ 80 % en `10b` | Se fija una raíz o se cambia el compuesto |
| 11 | Nombres propios | `11-nombres.csv`, 24 frases, mitad con {{W: name_mark}} … {{W: closer}} | El nombre oído completo; si reconoce el original | ≥ 95 % presentado; ≥ 80 % sin presentar | Marca obligatoria siempre, o cambio de la adaptación |
| 12 | Causa y relativas | `12-causa-y-relativas.csv`, 32, de ocho tipos | Aciertos por tipo | Cada tipo ≥ 85 % | Marca de causa obligatoria, o {{W: make}} |

## 4. Instrucciones para el participante

Léanse tal cual; tradúzcanse a su lengua.

1. «Probamos un idioma, no a usted. Si algo no se entiende, el error es del idioma.»
2. **1:** «Lea cada palabra en voz alta, una vez, a su ritmo. Antes puede mirar cinco minutos la tabla de sonidos.»
3. **2:** «Oirá una palabra. Marque cuál de las dos es. En la segunda parte, escriba una raya donde crea que termina cada palabra.»
4. **3 y 4:** «Oirá la oración dos veces. Escriba en su lengua lo que significa. Si no sabe, escriba la parte que entendió.»
5. **5:** «Lea la oración, con el diccionario a mano. Escriba lo primero que entendió. Después, si cabe otra lectura, escríbala. Diga de 1 a 5 si está seguro.»
6. **6:** «Diga si cada oración está bien o mal hecha. No se puntúa si es verdad.»
7. **7:** «Diga en el idioma lo que pide la tarjeta. Su compañero dirá en su lengua lo que entendió.»
8. **8 y 9:** «Lea la lámina en voz alta. Después, escriba a mano lo que oiga. Otra persona lo leerá.»
9. **10:** «Diga qué cree que significa cada palabra. Después, cree una para cada concepto.»
10. **11:** «Escriba el nombre de persona que oiga en cada frase.»
11. **12:** «Lea o escuche la oración y responda la pregunta. “No se dice” es una respuesta válida.»

## 5. Puntuación

- **2 puntos:** quién, qué y a quién coinciden. **1:** falta o cambia una parte, pero el hecho es el mismo. **0:** otro hecho, o nada.
- Una diferencia de estilo no resta.
- Cada resultado se da con su intervalo del 95 %. Se aprueba si el valor cumple el criterio **y** el límite inferior no queda más de 5 puntos por debajo.

## 6. Cuándo se podrá decir «validado»

Solo para lo probado y con las personas probadas. Por ejemplo: «comprensión validada con 30 adultos de 5 familias de lenguas». El idioma entero se dará por validado cuando pasen las doce. **Hoy no ha pasado ninguna.**

## 7. Qué se hace con los fallos

Cada cambio necesita una decisión nueva, con los datos. Después se repiten `python3 tests/run.py` y la prueba que falló, con personas nuevas.
