# El sitio

[jos-cab.github.io/kaisu](https://jos-cab.github.io/kaisu/) es la plataforma pública de Kaisu: curso, diccionario, traductor, voz y comparación. Es un sitio de archivos, sin servidor, sin cuentas, sin cookies y sin medir a quien lo visita.

## De dónde sale cada cosa

Nada se escribe dos veces. `site/build.py` arma las páginas a partir de las fuentes oficiales:

| Parte del sitio | Fuente |
| --- | --- |
| Las doce lecciones | `docs/source/es/manual.md`, cortado por títulos. Si el manual gana una sección y ninguna lección la usa, la construcción falla |
| Ejercicios | `examples/`, el diccionario y las tablas del manual |
| Diccionario | `dictionary/dictionary.json` |
| Traductor | `tools/translator/src/` |
| Comparación | `benchmarks/results/` y `benchmarks/corpus/` |
| Signos | `script-assets/spec/glyphs.json` |
| Documentos oficiales | `docs/source/` |
| Inicio, Escritura, Sonidos y Acerca | `site/builder/` y `site/content/`, con ejemplos comprobados por la gramática |

## Tecnologías

Python sin dependencias para construir, y HTML, CSS y JavaScript sin marcos ni empaquetador en la página. Se eligió así porque el sitio es sobre todo texto, porque el resto del repositorio ya es Python, y porque dentro de diez años seguirá funcionando sin actualizar nada.

```
site/
  build.py        construye site/dist
  builder/        plantillas, conversor de documentos, lecciones, signos
  content/        textos propios del sitio
  css/            identidad y componentes
  js/             app (común), signs, learn, dictionary, translate/, voice/
  audio/ fonts/ static/
  dist/           resultado; no se guarda en el repositorio
```

| Parte | Separación |
| --- | --- |
| Interfaz | `js/*.js`, `css/` |
| Motor del traductor | `tools/translator/src/`, dentro de un proceso aparte del navegador |
| Motor fonético | `js/voice/` |
| Datos | `dist/data/`, generados |

## Identidad: dos tintas

Cada sílaba de Kaisu es una consonante sobre una vocal. El sitio se imprime con esas dos tintas: **azul para la consonante, bermellón para la vocal**. En la tabla de persona y tiempo el color enseña la regla: la consonante dice quién, la vocal dice cuándo.

- **Logotipo:** el nombre escrito en sus propios signos, con la barra alta que marca un nombre.
- **Medidas:** las de los signos. Trazo 1, ancho 4, alto 7,75.
- **Letras:** Atkinson Hyperlegible Next, hecha para distinguir letras parecidas; Kaisu Fonética, un recorte de Andika con los símbolos fonéticos.
- **Navegación:** cada sección lleva su palabra en Kaisu, siempre una palabra oficial.
- **Claro y oscuro,** con contraste mínimo de 4,5 a 1 en el texto.

## Construir y ver

```
python3 site/build.py
python3 -m http.server -d site/dist 8000
```

Las direcciones son relativas: funciona igual en la raíz o en `/kaisu/`.

## Publicar

`.github/workflows/site.yml` se ejecuta con cada envío a `main` y también a mano, desde la pestaña Actions. Ejecuta las pruebas, construye el sitio y lo despliega en GitHub Pages. Si una prueba falla, no se publica nada y queda la versión anterior. No usa llaves personales, y las acciones están fijadas por su identificador exacto.

**Volver atrás:** en Actions, abre una ejecución anterior correcta y pulsa «Re-run all jobs»; o deshaz el cambio con `git revert` y envíalo.

## Mantener

| Para cambiar | Edita | Después |
| --- | --- | --- |
| Una lección | `docs/source/es/manual.md` | `tools/build_docs.py` |
| Una palabra | El procedimiento de [Notion y GitHub](sincronizacion.md) | Todo lo que indica esa página |
| Un texto del sitio | `site/content/` o `site/builder/pages.py` | `site/build.py` |
| La voz | [La voz](voz.md) | `tools/voice/pack.py` |
| Las acciones | Dependabot abre una solicitud al mes | Revisarla |

El navegador guarda el sitio para usarlo sin conexión. Cada construcción cambia el número de versión de esa copia, y quien visita el sitio recibe la nueva en la siguiente visita.

## Límites

- El curso y las herramientas están en español. En inglés están los documentos y el manual.
- La búsqueda del diccionario es por palabra y por significado en español, no por significado parecido.
- Solo Chrome, Firefox y Safari recientes: módulos de JavaScript y Web Audio.
