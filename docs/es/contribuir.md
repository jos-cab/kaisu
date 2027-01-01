# Contribuir

Kaisu es libre: se puede usar, copiar, cambiar y redistribuir sin pedir permiso ([licencias](https://github.com/jos-cab/kaisu/blob/main/LICENSES.md)). Esta página explica cómo participar en la versión **oficial**. Quien prefiera otra cosa puede hacer su propia variante.

## Qué quieres hacer

| Quiero… | Dónde | Qué pasa después |
| --- | --- | --- |
| Avisar de un error | [Formulario de error](https://github.com/jos-cab/kaisu/issues/new?template=1-error.yml) | Si no cambia el idioma, se corrige en la siguiente versión de parche |
| Mejorar el sitio, el traductor o la voz | [Formulario de mejora](https://github.com/jos-cab/kaisu/issues/new?template=2-mejora.yml) | Se conversa y, si hay acuerdo, se programa |
| Proponer una palabra | [Formulario de palabra](https://github.com/jos-cab/kaisu/issues/new?template=3-palabra.yml) | Empieza como **propuesta** |
| Proponer un cambio de gramática, sonidos o signos | [Formulario de gramática](https://github.com/jos-cab/kaisu/issues/new?template=4-gramatica.yml) | Empieza como **propuesta** |
| Hacer una prueba, sobre todo con personas | [Formulario de experimento](https://github.com/jos-cab/kaisu/issues/new?template=5-experimento.yml) | Se publica como **experimento**, salga como salga |
| Preguntar o conversar | [Conversaciones](https://github.com/jos-cab/kaisu/discussions) | |
| Enviar código o textos | [Solicitud de cambios](https://github.com/jos-cab/kaisu/compare) | Las pruebas se ejecutan solas |

Se puede escribir en español o en inglés.

## Los cuatro estados de un cambio del idioma

Nada pasa de un estado a otro de forma automática.

| Estado | Qué es | Dónde está | ¿Es Kaisu oficial? |
| --- | --- | --- | --- |
| **Propuesta** | Una idea escrita, con su motivo y sus ejemplos | Un aviso de GitHub con la etiqueta `propuesta` | No |
| **Experimento** | Una propuesta que se está midiendo, en una rama o en un estudio | Etiqueta `experimento`, con método y datos | No |
| **Cambio aceptado** | El autor la aprobó y tiene número **CLD** | La base Decisions, en Notion, estado *Approved* | Todavía no |
| **Incorporado** | Está en el diccionario o en la gramática, con sus pruebas, en una versión publicada | `CHANGELOG.md`, [resumen de decisiones](decisiones.md), estado *Implemented* | **Sí** |

Por eso una propuesta con muchos apoyos sigue siendo una propuesta. Las herramientas lo hacen cumplir: la que actualiza el diccionario se niega a funcionar sin un número de decisión.

## Proponer una palabra

Antes de proponer, comprueba que hace falta:

1. **Búscala** en el [diccionario](diccionario-completo.md), también por sinónimos.
2. **Prueba con un compuesto.** Cualquier hablante puede crear uno siguiendo las reglas de [Palabras, nombres y números](palabras.md): no necesita permiso ni entrar en el diccionario. Solo se fijan los compuestos cuyo significado es más concreto que la suma de sus partes.
3. **Prueba con una explicación** de dos o tres palabras.

Una **raíz** nueva se justifica si la idea es frecuente (el criterio en vigor es de unos 25 usos por millón de palabras, CLD-27) y las otras salidas resultan largas o confusas.

La propuesta debe traer:

- el significado, en una oración que no use la propia palabra, y lo que **no** significa;
- la clase (cosa, evento, cualidad…) y, si es un evento, qué puede llevar detrás: [Guía del diccionario](diccionario.md);
- tres oraciones donde haga falta, en español o en inglés;
- cómo se diría hoy sin ella.

**No hace falta proponer la forma.** La asigna el programa `tools/free_forms.py` entre las que están libres y no se confunden con otras. Una forma ya asignada no se mueve nunca, y la de una palabra retirada no se reutiliza.

## Proponer un cambio de gramática

Cuenta qué no se puede decir hoy, o qué se entiende mal, con ejemplos reales. Después:

- escribe la regla nueva en una o dos oraciones;
- di qué regla de [Gramática](gramatica.md) cambia y qué textos correctos dejarían de serlo;
- da al menos cinco ejemplos correctos y dos que deban rechazarse;
- busca el caso que peor le sienta a tu regla y ponlo también.

## Criterios de revisión

Una propuesta del idioma se revisa con estas preguntas, en este orden:

1. **Necesidad.** ¿Resuelve un problema que existe, con ejemplos?
2. **Coherencia.** ¿Sigue las reglas en vigor, sin crear una excepción?
3. **Claridad.** ¿Cada oración sigue teniendo una sola lectura oficial? ¿Se sigue sabiendo dónde termina cada palabra?
4. **Distancia.** Si trae una forma, ¿se distingue de las demás según [Fonología](fonologia.md)?
5. **Costo.** ¿Cuánto hay que aprender de más, y cuántos textos dejan de ser correctos?
6. **Pruebas.** ¿Qué lo demuestra? Un dato con personas pesa más que uno de un programa, y uno de un programa más que una opinión.

**No es un motivo válido** que el idioma quede mejor en la [comparación con otras lenguas](https://github.com/jos-cab/kaisu/blob/main/benchmarks/REPORT.md). Ahorrar sílabas nunca justifica por sí solo un cambio.

La respuesta se escribe en el mismo aviso, también cuando es no. Lo rechazado se conserva con su motivo.

## Hacer un experimento

Lo que más falta hace son **personas**: aprender una lección, escuchar y repetir, leer los signos. Hay un [plan](pruebas-con-personas.md) y materiales listos en `human-tests/`.

- Escribe antes qué vas a medir y qué resultado te haría cambiar de idea.
- Publica todo, también lo que salga mal para Kaisu.
- No publiques nombres, voces ni datos de quienes participen sin su permiso por escrito.
- Di cuántas personas eran y cómo se eligieron. Tres amigos son una prueba útil, no una validación.

## Enviar código o textos

```
git clone https://github.com/jos-cab/kaisu
cd kaisu
python3 tests/run.py          todas las pruebas
python3 site/build.py         construye el sitio en site/dist
python3 -m http.server -d site/dist 8000
```

Hace falta Python 3.11 o posterior y Node 22 o posterior. Nada más es obligatorio.

- Edita siempre la fuente, nunca el archivo generado: la tabla está en [CONTRIBUTING.md](https://github.com/jos-cab/kaisu/blob/main/CONTRIBUTING.md).
- Los ejemplos se escriben como **glosa** y el programa pone el texto en Kaisu. Así no puede entrar un ejemplo incorrecto.
- Un cambio pequeño y explicado se revisa antes que uno grande.

## Licencia de lo que aportas

No se pide ceder derechos ni firmar un contrato. Lo que envíes queda bajo la misma licencia que el archivo que cambias: **CC BY 4.0** para textos, diccionario y demás contenido, **MIT** para programas. Sigues siendo titular de tu parte.

En las solicitudes de cambios pedimos una línea `Signed-off-by: Nombre <correo>`, que se añade con `git commit -s`. Significa que aceptas el [certificado de origen](https://developercertificate.org/): que lo escribiste tú o que tienes derecho a enviarlo. Evita que entre material ajeno por error. Puedes usar un seudónimo y la dirección `noreply` de GitHub. Para los avisos y propuestas no hace falta.

No envíes material de otros proyectos sin decir de dónde sale y con qué licencia. Lo que no permite uso comercial o adaptaciones no se puede incluir.

## Historial de decisiones

Cada regla en vigor tiene un número, un motivo y las alternativas que se descartaron. El resumen está en [Decisiones](decisiones.md). Lo anterior a la versión 1.0 se conserva en el archivo del proyecto y no está en vigor.

## Trato

Se critican las ideas, no a las personas. Los avisos con insultos, acoso o publicidad se cierran.
