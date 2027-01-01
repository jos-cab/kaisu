# Escritura en columnas 2.0

Decisiones: CLD-29 y CLD-37. Implementación: `kaisu/script/`. Norma: `script-assets/spec/`.

El texto en letras latinas es la forma **canónica**. Los signos propios dicen lo mismo, sílaba por sílaba, y un programa pasa de una a otra sin pérdida.

![Los signos](../../script-assets/charts/1-signs-es.png)

## 1. La sílaba

Cada sílaba es **una columna**:

- **Arriba, la consonante. Abajo, la vocal.**
- **A la derecha, lo que se añade:** arriba la *j* o *w* que sigue a la consonante; abajo la *n, l* o *k* final.

| | Trazos |
| --- | --- |
| Consonantes | p portal · t martillo · k cuña · b portal cerrado · d martillo con base · g cuña cerrada · m rieles · n cruz · l poste · j esquina alta · w onda alta · h barra · c arco · s rombo |
| Vocales | i esquina · e horquilla · a rampa · o lazo · u onda · ai rampa con base · au rampa con techo · oi poste y anillo |
| Añadidos | j poste arriba · w barra arriba · l poste abajo · n barra abajo · k gancho abajo |

**Regla de memoria:** b, d, g son p, t, k **cerradas**.

## 2. Palabras y nombres

- Entre sílabas de una palabra, un hueco pequeño; entre palabras, uno de más del doble. El rombo de la *s* confirma que la palabra sigue.
- Un **nombre** empieza con una barra alta. En letras latinas, con mayúscula.
- Un guion une las partes de un compuesto.

## 3. Puntuación y números

Coma, punto, dos puntos, interrogación, exclamación, comillas y paréntesis tienen el uso normal. La interrogación no sustituye a la palabra {{W: q}}: las dos van siempre.

Las cifras son diez signos propios, en base diez. Hay notación para álgebra y química. Un texto ajeno se conserva entre ‹ ›.

![Oraciones](../../script-assets/charts/2-sentences-es.png)

## 4. Orientación

Un renglón puede girarse o reflejarse: se reconoce la orientación por la forma de los signos. El programa lee las ocho. Límite conocido: un renglón aislado formado solo por palabras con *w* y *h* iniciales no tiene referencia de altura.

## 5. Usarla

```
python3 -m kaisu draw "mi wal man." -o salida.svg
```

- **Fuente:** `script-assets/font/Columna-Regular.ttf` y `Columna-Amplia.ttf`, esta con más espacio. Se escribe en letras latinas y la fuente forma las columnas.
- **Código interno:** de uno a tres bytes por sílaba. Usa una zona privada de Unicode: **no** es una codificación oficial.

## 6. Qué se sabe y qué no

- **Comprobado por programa:** los 447 signos de sílaba son distintos; la fuente y el dibujo coinciden; se leen de vuelta desde la imagen sin errores.
- **Medido:** el mismo contenido ocupa un 69 % menos que con la escritura y el idioma anteriores.
- **Sin probar con personas:** legibilidad, aprendizaje, velocidad, escritura a mano y dislexia. **No está validada para dislexia.**
