# Palabras nuevas, nombres y números

Decisiones: CLD-27, CLD-28, CLD-32, CLD-34 y CLD-35. Implementación: `kaisu/names.py`, `kaisu/numbers.py` y `dictionary/compounds.csv`.

## 1. Compuestos

**Primero lo que la cosa es; después lo que la distingue.** Es el mismo orden que en la frase, así que no hay una regla nueva.

| Compuesto | Partes | Significado |
| --- | --- | --- |
| {{W: clothes-foot}} | ropa + pie | zapato |
| {{W: person-heal}} | persona + curar | médico |
| {{W: room-cook}} | cuarto + cocinar | cocina |
| {{W: opp-happy}} | contrario + feliz | triste |

- Se escriben con guion y se pronuncian seguidos, sin ningún sonido de unión.
- Un **evento** solo puede describir directamente a una cosa dentro de un compuesto: {{W: person-write}} «escritor». Fuera de él hace falta **ci**: {{T: person CI write .}} «la persona que escribe».
- Un compuesto se porta como su primera parte: {{W: clothes-foot}} es una cosa, {{W: search-know}} «investigar» es un evento.
- Series regulares:
  - **person-** quien se dedica a algo; **thing-** objeto para algo; **place-** lugar para algo; **science-** estudio de algo.
  - **property-** la cualidad como cosa: {{W: property-hot}} «temperatura».
  - **opp-** el contrario. No cambia la clase.
  - **part-** una parte: {{W: part-body}} «órgano».
- Cualquier hablante puede crear un compuesto nuevo. El diccionario **fija** 414 porque su significado es más estrecho que la suma de sus partes.

### Cuándo crear una raíz

Una raíz nueva cuesta memoria y una forma corta. Se crea solo si se cumplen las tres:

1. Ninguna raíz, regla o compuesto lo dice con claridad.
2. El concepto se usa al menos **25 veces por millón de palabras**, o es básico y su compuesto resultaría confuso.
3. Su definición no depende de otra raíz que se pueda usar en su lugar.

Con esas reglas, de las 1.188 raíces del prototipo quedaron 623. Las demás se dicen con reglas, compuestos o frases, y todas tienen su equivalencia en `dictionary/history.csv`. Cuatro raíces básicas están algo por debajo de 25: oveja, ratón, hierba y acostarse.

## 2. Nombres propios

Los nombres se adaptan desde su **pronunciación**, no desde su escritura.

1. **Una sílaba por cada vocal.** Nunca se añade una vocal.
2. Cada sonido pasa al más cercano del idioma: f→p, v→b, r→l, z→s, «sh» y «ch»→c, ñ→n.
3. Si antes de una vocal no hay consonante, se pone *h* al principio; tras *i, e*, *j*; tras *o, u*, *w*.
4. Al principio, *s* pasa a *c*.
5. De un grupo de consonantes se conserva lo que cabe en la sílaba; lo demás se pierde.
6. Al final de sílaba solo quedan *n, l, k*.
7. Si saldría la palabra *wise*, su *s* pasa a *c*.

| Nombre | Pronunciación | En el idioma |
| --- | --- | --- |
| Ana | ana | {{N: ana}} |
| Carmen | kaɾmen | {{N: kaɾmen}} |
| María | maɾia | {{N: maɾia}} |
| Sofía | sofia | {{N: sofia}} |
| William | wɪljəm | {{N: wɪljəm}} |
| Yuki | jɯki | {{N: jɯki}} |

Se escriben con mayúscula. La adaptación es la forma por defecto; si suena mal en la lengua de su dueño, como *Pedo* para Pedro, este puede elegir otra forma válida. De 112 nombres de prueba salen 109 formas distintas; coinciden Louis y Li, John y Zhang, Minh y Ming.

**Presentar un nombre al hablar.** La primera vez que se dice un nombre desconocido, va entre {{W: name_mark}} y {{W: closer}}: {{T: name MO LI name_mark =Ana closer .}} «me llamo Ana». Así se sabe dónde empieza y termina, aunque su forma coincida con palabras del idioma. Después basta el nombre. En la escritura no hace falta: lo señala el signo de nombre.

Puede conservarse el nombre en su escritura original, entre ‹ ›. Entonces no tiene pronunciación en el idioma.

## 3. Números

| Número | Se dice |
| --- | --- |
| 0 a 4 | {{W: zero}}, {{W: one}}, {{W: two}}, {{W: three}}, {{W: four}} |
| 5 a 9 | {{W: five}}, {{W: six}}, {{W: seven}}, {{W: eight}}, {{W: nine}} |
| 10, 100, 1.000, 1.000.000 | {{W: ten}}, {{W: hundred}}, {{W: thousand}}, {{W: million}} |

- **Cifra + potencia, de mayor a menor.** 23: {{W: two ten three}}. 1906: {{W: thousand nine hundred six}}.
- «Uno» no se dice delante de una potencia: 10 es {{W: ten}}.
- El número va tras la cosa: {{T: day three .}} «tres días».
- **Orden:** {{W: nth}} + número: {{T: day nth three .}} «tercer día». «Primero» es {{W: first}}.
- **Decimales:** {{W: point}} y las cifras una a una: 3,14 es {{W: three point one four}}.
- **Códigos y teléfonos:** las cifras una a una.
- **Por ciento:** {{W: part-hundred}}: {{T: person part-hundred two ten .}} «el 20 % de las personas».
- **Veces:** {{T: MA see LO at time three .}} «lo vi tres veces».

La base es diez.
