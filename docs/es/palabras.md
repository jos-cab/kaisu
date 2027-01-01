# Palabras nuevas, nombres y números

Decisiones: CLD-27, CLD-28, CLD-32, CLD-34 y CLD-35. Implementación: `kaisu/names.py`, `kaisu/numbers.py` y `dictionary/compounds.csv`.

## 1. Compuestos

**Primero lo que la cosa es; después lo que la distingue.** Es el mismo orden que en la frase, así que no hay una regla nueva.

| Compuesto | Partes | Significado |
| --- | --- | --- |
| **lol-lil** | ropa + pie | zapato |
| **cau-cin** | persona + curar | médico |
| **twe-wolsul** | cuarto + cocinar | cocina |
| **nal-hel** | contrario + feliz | triste |

- Se escriben con guion y se pronuncian seguidos, sin ningún sonido de unión.
- Un **evento** solo puede describir directamente a una cosa dentro de un compuesto: **cau-gwe** «escritor». Fuera de él hace falta **ci**: **cau ci gwe.** «la persona que escribe».
- Un compuesto se porta como su primera parte: **lol-lil** es una cosa, **gwal-col** «investigar» es un evento.
- Series regulares:
  - **person-** quien se dedica a algo; **thing-** objeto para algo; **place-** lugar para algo; **science-** estudio de algo.
  - **property-** la cualidad como cosa: **waun-kun** «temperatura».
  - **opp-** el contrario. No cambia la clase.
  - **part-** una parte: **twak-gok** «órgano».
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
| Ana | ana | **Hana** |
| Carmen | kaɾmen | **Kalmen** |
| María | maɾia | **Malija** |
| Sofía | sofia | **Copija** |
| William | wɪljəm | **Wiljen** |
| Yuki | jɯki | **Juki** |

Se escriben con mayúscula. La adaptación es la forma por defecto; si suena mal en la lengua de su dueño, como *Pedo* para Pedro, este puede elegir otra forma válida. De 112 nombres de prueba salen 109 formas distintas; coinciden Louis y Li, John y Zhang, Minh y Ming.

**Presentar un nombre al hablar.** La primera vez que se dice un nombre desconocido, va entre **nisu** y **wise**: **cil mo li nisu Hana wise.** «me llamo Ana». Así se sabe dónde empieza y termina, aunque su forma coincida con palabras del idioma. Después basta el nombre. En la escritura no hace falta: lo señala el signo de nombre.

Puede conservarse el nombre en su escritura original, entre ‹ ›. Entonces no tiene pronunciación en el idioma.

## 3. Números

| Número | Se dice |
| --- | --- |
| 0 a 4 | **bak**, **pja**, **loin**, **kaun**, **pal** |
| 5 a 9 | **dul**, **bin**, **bai**, **bau**, **ban** |
| 10, 100, 1.000, 1.000.000 | **bik**, **kain**, **mel**, **wausoi** |

- **Cifra + potencia, de mayor a menor.** 23: **loin bik kaun**. 1906: **mel ban kain bin**.
- «Uno» no se dice delante de una potencia: 10 es **bik**.
- El número va tras la cosa: **coin kaun.** «tres días».
- **Orden:** **bol** + número: **coin bol kaun.** «tercer día». «Primero» es **hin**.
- **Decimales:** **bjal** y las cifras una a una: 3,14 es **kaun bjal pja pal**.
- **Códigos y teléfonos:** las cifras una a una.
- **Por ciento:** **twak-kain**: **cau twak-kain loin bik.** «el 20 % de las personas».
- **Veces:** **ma wok lo je wa kaun.** «lo vi tres veces».

La base es diez.
