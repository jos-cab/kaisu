# Fonología 1.0

Decisiones: CLD-7, CLD-19, CLD-20, CLD-21 y CLD-33. Implementación: `kaisu/phonology.py`.

## 1. Sonidos

| Letra | Sonido | Nota |
| --- | --- | --- |
| p t k | /p t k/ | Como en español; pueden llevar aspiración |
| b d g | /b d g/ | Sonoras. *g* siempre como en «gato» |
| m n | /m n/ | |
| l | /l/ | También vale una r suave |
| j w | /j w/ | *j* como la «i» de «hielo»; *w* como la «u» de «hueso» |
| h | /h/ | Vale también la «j» española |
| c | /t͡ʃ/ | Como «ch» |
| s | /s/ | **Solo dentro de palabra**, nunca al principio |
| i e a o u | /i e a o u/ | Como en español |
| ai au oi | /ai̯ au̯ oi̯/ | Una sola sílaba |

Las variantes de la tabla son equivalentes: no cambian el significado. No hay tono, y la melodía nunca cambia lo que se dice. Se aconseja acentuar la primera sílaba de cada palabra, pero el acento tampoco distingue palabras.

## 2. Sílaba

**Consonante + (j o w) + vocal + (n, l o k).**

- La consonante es obligatoria.
- *j* puede seguir a **p b g m h**, y solo ante *a, o, u, au*: {{W: girl}} «niña», {{W: here}} «aquí».
- *w* puede seguir a **t d g h**, y solo ante *a, e, i, ai*: {{W: father}} «padre», {{W: above}} «encima».
- Tras *ai, au, oi* solo puede cerrar *n*: {{W: three}} «tres».
- No existen *ji* ni *wu*.

Salen **447 sílabas** que pueden empezar palabra.

## 3. Palabra

Una palabra es **una sílaba**, o una sílaba seguida de una o dos partes internas que empiezan por **s**: {{W: water}} «agua», {{W: animal}} «animal». Hoy ninguna raíz pasa de dos sílabas.

Puede terminar en vocal, diptongo, *n*, *l* o *k*. Ya no hace falta ninguna terminación.

## 4. Dónde termina cada palabra

> **Empieza una palabra en cada sílaba que no comienza por s.**

Y una consonante entre dos vocales pertenece siempre a la segunda. Con esas dos reglas, cualquier cadena se divide de una sola manera, sin pausas:

`miwalman` → {{T: MI want water .}}

La comprobación por programa recorre las 447 × 447 parejas de sílabas y 24.000 cadenas del diccionario: ninguna admite otra división.

**Dos consonantes iguales.** Cuando una palabra termina y la siguiente empieza por la misma consonante, se pronuncian **las dos**, o una alargada: por ejemplo, las dos *l* de {{W: girl LI}}. Es el punto delicado de este diseño: si se dijera una sola consonante, en el 2,8 % de los límites medidos saldría otra palabra. Solo una prueba con personas dirá si importa.

## 5. Distancia entre formas

- Contrastes débiles: **p/t/k, b/d/g, m/n, i/e, o/u**. Son los que más se confunden con ruido.
- Ninguna pareja de raíces de una sílaba se distingue **solo** por contrastes débiles si son del mismo campo, si el diccionario las da por cercanas u opuestas, o si son palabras gramaticales. Entre raíces de dos sílabas no ocurre nunca.
- */s/* nunca es la única diferencia entre dos palabras.
- Entre campos lejanos quedan 190 parejas delicadas, permitidas a propósito: el contexto las separa.

## 6. Largo

El largo depende de la frecuencia de uso: las 340 raíces más frecuentes tienen una sílaba; las otras 283, dos. Las 30 sílabas de persona y tiempo también son de una.

Una forma asignada **no se mueve**. Si el uso de una palabra cambia, su forma sigue igual.
