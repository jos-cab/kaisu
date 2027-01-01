"""The frame of every page: head, rail of signs, footer, and where things are."""
import html, json
from . import signs
REPO = 'https://github.com/jos-cab/kaisu'; SITE = 'https://jos-cab.github.io/kaisu/'
# address, Kaisu word of the section (all official words), label, description for the menu
NAV = [('', 'Kaisu', 'Inicio', 'El idioma en una mirada'), ('aprender/', 'hain', 'Aprender', 'Doce lecciones, desde cero'), ('diccionario/', 'mju', 'Diccionario', 'Todas las palabras, con sonido'), ('traductor/', 'gwik', 'Traductor', 'Español y Kaisu, con análisis'),
       ('escritura/', 'gwe', 'Escritura', 'Las letras y los signos'), ('pronunciacion/', 'dain', 'Sonidos', 'Pronunciación y audio'), ('benchmarks/', 'hwisul', 'Benchmarks', 'Comparación con seis lenguas'), ('acerca/', 'col', 'Acerca', 'Historia, estado y límites'), ('contribuir/', 'mai', 'Contribuir', 'Proponer, corregir, programar')]
NAV_EN = [('en/', 'Kaisu', 'Overview', ''), ('en/manual/', 'hain', 'Manual', ''), ('en/full-dictionary/', 'mju', 'Dictionary', ''), ('en/grammar/', 'lansal', 'Grammar', ''), ('en/writing/', 'gwe', 'Writing', ''), ('en/phonology/', 'dain', 'Sounds', ''), ('en/validation/', 'col', 'Validation', ''), ('en/contributing/', 'mai', 'Contribute', '')]
T = dict(es=dict(skip='Saltar al contenido', menu='Menú', nav='Secciones', theme='Cambiar entre claro y oscuro', other='English', foot='Textos y datos: <a href="{r}acerca/#licencias">CC BY 4.0</a>. Programas: <a href="{r}acerca/#licencias">MIT</a>.', made='Kaisu {v}. Diseñado, implementado y evaluado con inteligencia artificial. Ninguna persona lo ha aprendido todavía: falta la validación humana.', repo='Repositorio', ref='Documentos oficiales', rep='Avisar de un error en esta página'),
         en=dict(skip='Skip to content', menu='Menu', nav='Sections', theme='Switch between light and dark', other='Español', foot='Texts and data: <a href="{r}acerca/#licencias">CC BY 4.0</a>. Code: <a href="{r}acerca/#licencias">MIT</a>.', made='Kaisu {v}. Designed, implemented and evaluated with artificial intelligence. No person has learned it yet: human validation is still missing.', repo='Repository', ref='Official documents', rep='Report a problem on this page'))
VERSION = '?'
def head_sign(w): return f'<span class="k-sign" data-say="{w}">{signs.svg(w)}</span>'
def page(path, title, desc, body, lang='es', scripts=(), cls='', head='', root=None, noindex=False, alt=None, h1=None):
    """path: address inside the site, '' for the first page. root: how to get from here to the top"""
    r = root if root is not None else '../' * path.count('/'); t = T[lang]; e = lambda s: html.escape(s, quote=True); full = title if path == '' else f'{title} · Kaisu'; nav = NAV if lang == 'es' else NAV_EN
    def here(a): return a == path or (a not in ('', 'en/') and path.startswith(a))
    items = ''.join(f'<li><a href="{r}{a}"{" aria-current=page" if here(a) else ""}>{signs.svg(w)}<span class="l">{l}</span>' + (f'<span class="d">{d}</span>' if d else '') + '</a></li>' for a, w, l, d in nav)
    other = alt if alt is not None else ('en/' if lang == 'es' else ''); js = ''.join(f'<script type="module" src="{r}{s}"></script>' for s in ('js/app.js', *scripts))
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Kaisu', 'url': SITE, 'inLanguage': ['es', 'en'], 'license': 'https://creativecommons.org/licenses/by/4.0/', 'description': desc}, ensure_ascii=False) if path == '' else None
    return f'''<!DOCTYPE html>
<html lang="{lang}" data-root="{r}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{SITE}{path}">'}
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Kaisu, un idioma construido"><meta property="og:locale" content="{'es_ES' if lang == 'es' else 'en_US'}"><meta property="og:site_name" content="Kaisu"><meta name="twitter:card" content="summary_large_image">
{f'<link rel="alternate" hreflang="{"en" if lang == "es" else "es"}" href="{SITE}{alt}"><link rel="alternate" hreflang="{lang}" href="{SITE}{path}">' if alt is not None else ''}
<meta name="theme-color" content="#F7F8FB" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0E1430" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{r}icon.svg" type="image/svg+xml"><link rel="icon" href="{r}icon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="{r}icon-180.png"><link rel="manifest" href="{r}manifest.webmanifest">
<link rel="preload" href="{r}fonts/atkinson-hyperlegible-next-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}fonts/KaisuFonetica-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/site.css">
<script>try{{const t=localStorage.getItem('kaisu.theme');if(t)document.documentElement.dataset.theme=t}}catch{{}}</script>{f'<script type="application/ld+json">{ld}</script>' if ld else ''}{head}
</head>
<body class="{cls}">
<a class="skip" href="#contenido">{t['skip']}</a>
<header class="rail">
<a class="mark" href="{r}{'' if lang == 'es' else 'en/'}" aria-label="Kaisu">{signs.svg('Kaisu')}<span>Kaisu</span></a>
<button class="menu" type="button" aria-expanded="false" aria-controls="nav"><span>{t['menu']}</span></button>
<nav id="nav" aria-label="{t['nav']}"><ul>{items}</ul></nav>
<div class="tools"><button class="theme" type="button" aria-label="{t['theme']}" title="{t['theme']}"></button><a class="lang" href="{r}{other}" hreflang="{'en' if lang == 'es' else 'es'}" lang="{'en' if lang == 'es' else 'es'}">{t['other']}</a></div>
</header>
<main id="contenido" tabindex="-1">
{body}
</main>
<footer>
<p class="colophon">{t['made'].format(v=VERSION)}</p>
<p>{t['foot'].format(r=r)}</p>
<p class="links"><a href="{REPO}">{t['repo']}</a><a href="{r}{'referencia/' if lang == 'es' else 'en/'}">{t['ref']}</a><a href="{REPO}/issues/new?template=1-error.yml">{t['rep']}</a></p>
</footer>
{js}
</body>
</html>
'''
def title(word, h1, lead='', cls=''):
    """the head of a section: its Kaisu word in large signs, its name and one paragraph"""
    from .docs import kaisu
    from kaisu import text
    return f'<header class="title {cls}"><button class="bigsign" type="button" data-say="{word}" aria-label="Escuchar {word}">{signs.svg(word)}</button><div><p class="kick">{kaisu(word)} <span class="ipa">/{text.pronounce(text.read(word))}/</span></p><h1>{h1}</h1>{f"<p class=lead>{lead}</p>" if lead else ""}</div></header>'
