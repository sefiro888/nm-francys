"""NM Francy's · idiomas (ES → gallego y portugués de Brasil) sobre las páginas ya generadas.

    python -X utf8 tools/i18n.py extraer   # textos traducibles → data/i18n/fuente.tsv (número · texto)
    python -X utf8 tools/i18n.py           # crea gl/ y pt/ con data/i18n/gl.tsv y pt.tsv y pone el selector de idioma

Unidad de traducción = nodo de texto, atributo visible, meta, texto del mensaje de WhatsApp o cadena de JSON.
No se traducen: las citas de las reseñas (textos reales de clientas), nombres propios sueltos, precios y horas."""
import glob, html as H, json, os, re, sys
from urllib.parse import quote, unquote

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DIR = os.path.join(BASE, 'data', 'i18n')
LANGS = {'gl': ('gl', 'gl_ES', 'GL', 'Galego', 'es'), 'pt': ('pt-BR', 'pt_BR', 'PT', 'Português', 'pt')}  # html lang, og locale, abreviatura, nombre, idioma de Booksy
TITULO = {'es': 'Español', 'gl': 'Galego', 'pt': 'Português'}
ABR = {'es': 'ES', 'gl': 'GL', 'pt': 'PT'}
FLAG = {
    'es': '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#AA151B"/><rect y="5" width="30" height="10" fill="#F1BF00"/></svg>',
    'gl': '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#fff"/><path d="M0 0 30 20" stroke="#0099CC" stroke-width="5"/></svg>',
    'pt': '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#009C3B"/><path d="M15 2.4 27.4 10 15 17.6 2.6 10z" fill="#FEDF00"/><circle cx="15" cy="10" r="4.6" fill="#002776"/><path d="M10.6 9.1c3-1 6.4-.6 8.9 1.3" stroke="#fff" stroke-width=".8" fill="none"/></svg>',
}

SKIP = re.compile(r'<p>“.*?”</p>|<span><b>[^<]*</b>(?=[^<]*</span><span class="src">)|<blockquote>.*?</blockquote>|<script(?! type="application/(?:ld\+)?json")\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|<span class="lang-slot">.*?</span><!--/lang-->|<svg\b.*?</svg>', re.S)
TEXT = re.compile(r'>([^<>]+)<')
ATTR = re.compile(r'\b(alt|aria-label|title|placeholder|data-rot|data-serv|data-info)="([^"]*)"')
META = re.compile(r'(<meta (?:name="description"|property="og:title"|property="og:description"|name="twitter:title"|name="twitter:description") content=")([^"]*)(")')
WA = re.compile(r'(https://wa\.me/\d+\?text=)([^"&]*)')
JSON_S = re.compile(r'(<script type="application/(?:ld\+)?json">)(.*?)(</script>)', re.S)
NOTRAD = re.compile(r'^[\d\s.,:;/+×x·–—\-−%€$()★☆→←↗↓↑#@&*|"“”«»‹›…!?¡¿]*(h|min|€)?[\d\s.,:;/+·–\-€()]*$', re.I)
PROPIOS = {'NM Francy’s', 'Francy’s', 'Booksy', 'Google', 'Instagram', 'Facebook', 'WhatsApp', 'Francys', 'Nina', 'María', 'Thaís', 'A Coruña', 'Los Mallos', 'TikTok', 'Soft Gel', 'Kim K', 'Fox Eyes'}

def limpio(t): return re.sub(r'\s+', ' ', H.unescape(t)).strip()

def traducible(t):
    if len(t) < 2 or not re.search(r'[A-Za-zÁÉÍÓÚáéíóúÑñÜüÇç]{2}', t): return False
    if NOTRAD.match(t) or t in PROPIOS: return False
    if re.match(r'^\d+\s*h(\s*\d+\s*min)?$|^\d+\s*min$', t): return False
    if re.match(r'^(https?:|mailto:|tel:|@[\w.]+$|#)', t) or re.match(r'^[\w.-]+\.(html|webp|jpg|png|js|css)$', t): return False
    if re.match(r'^[\w.+-]+@[\w.-]+$', t): return False
    return True

# reglas: una parte variable (precio, duración…) dentro de una frase fija
REGLAS = [
    (r'^(.+) · agenda abierta en este servicio$', '{} · axenda aberta neste servizo', '{} · agenda aberta neste serviço'),
    (r'^(\d+) servicios$', '{} servizos', '{} serviços'),
    (r'^(\d+) opciones$', '{} opcións', '{} opções'),
    (r'^Duración: (.+)$', 'Duración: {}', 'Duração: {}'),
    (r'^(\d+) opciones: elige la tuya y reserva$', '{} opcións: escolle a túa e reserva', '{} opções: escolha a sua e reserve'),
    (r'^hace (\d+) meses$', 'hai {} meses', 'há {} meses'),
    (r'^hace (\d+) semanas$', 'hai {} semanas', 'há {} semanas'),
    (r'^hace (\d+) días$', 'hai {} días', 'há {} dias'),
    (r'^hace (\d+) años$', 'hai {} anos', 'há {} anos'),
    (r'^(\d) de 5 estrellas$', '{} de 5 estrelas', '{} de 5 estrelas'),
]
def regla(t, lang):
    for rx, gl, pt in REGLAS:
        m = re.match(rx, t)
        if m: return (gl if lang == 'gl' else pt).format(m.group(1))
    return None

def proteger(src):
    blocks = []
    # el bloque protegido queda marcado como si fuera una etiqueta, así el texto pegado a él se sigue traduciendo
    def keep(m): blocks.append(m.group(0)); return '<\x00%d\x00>' % (len(blocks) - 1)
    return SKIP.sub(keep, src), blocks

def restaurar(s, blocks):
    for _ in range(3): s = re.sub('<?\x00(\\d+)\x00>?', lambda m: blocks[int(m.group(1))], s)
    return s

def walk_json(o, fn):
    if isinstance(o, dict): return {k: (walk_json(v, fn) if k not in ('@context', '@type', 'url', 'image', 'telephone', 'email', 'sameAs', 'id', 'img', 'opens', 'closes', 'dayOfWeek', 'p', 'd', 'streetAddress', 'postalCode', 'addressLocality', 'addressRegion', 'addressCountry', 'priceRange', 'ratingValue', 'reviewCount') else v) for k, v in o.items()}
    if isinstance(o, list): return [walk_json(v, fn) for v in o]
    if isinstance(o, str): return fn(o)
    return o

def unidades(src):
    s, _ = proteger(src)
    out = []
    def add(t):
        t = limpio(t)
        if traducible(t) and '\x00' not in t and not regla(t, 'gl'): out.append(t)
    for m in META.finditer(s): add(m.group(2))
    for m in TEXT.finditer(JSON_S.sub('', s)): add(m.group(1))
    for m in ATTR.finditer(s):
        if m.group(1) == 'data-rot':
            for p in H.unescape(m.group(2)).split('|'): add(p)
        else: add(m.group(2))
    for m in WA.finditer(s): add(unquote(m.group(2)))
    for m in JSON_S.finditer(s):
        try: walk_json(json.loads(m.group(2)), lambda x: (add(x), x)[1])
        except Exception: pass
    return out

def traducir(src, D, lang, falta):
    def tr(t):
        if t in D: return D[t]
        r = regla(t, lang)
        if r is not None: return r
        falta.add(t); return t
    s, blocks = proteger(src)
    s = META.sub(lambda m: m.group(1) + (H.escape(tr(limpio(m.group(2))), True) if traducible(limpio(m.group(2))) else m.group(2)) + m.group(3), s)
    def txt(m):
        raw = m.group(1); t = limpio(raw)
        if not traducible(t) or '\x00' in raw: return m.group(0)
        lead = raw[:len(raw) - len(raw.lstrip())]; trail = raw[len(raw.rstrip()):]
        return '>' + lead + H.escape(tr(t), False) + trail + '<'
    def json_s(m):
        try: j = json.loads(m.group(2))
        except Exception: return m.group(0)
        f = lambda x: tr(limpio(x)) if traducible(limpio(x)) else x
        blocks.append(m.group(1) + json.dumps(walk_json(j, f), ensure_ascii=False) + m.group(3)); return '\x00%d\x00' % (len(blocks) - 1)
    s = JSON_S.sub(json_s, s)
    s = TEXT.sub(txt, s)
    def attr(m):
        v = limpio(m.group(2))
        if m.group(1) == 'data-rot': return 'data-rot="%s"' % H.escape('|'.join(tr(p) for p in v.split('|')), True)
        return '%s="%s"' % (m.group(1), H.escape(tr(v), True)) if traducible(v) else m.group(0)
    s = ATTR.sub(attr, s)
    def wa(m):
        raw = unquote(m.group(2)); t = limpio(raw)
        if not traducible(t): return m.group(0)
        return m.group(1) + quote(tr(t) + (' ' if raw.endswith(' ') else ''), safe='')
    s = WA.sub(wa, s)
    return restaurar(s, blocks)

# ------------------------------------------------------------------ selector de idioma
def hrefs(f, cur):
    up = '' if cur == 'es' else '../'
    return {'es': up + f, 'gl': (up + 'gl/' + f) if cur != 'gl' else f, 'pt': (up + 'pt/' + f) if cur != 'pt' else f}

def selector(f, cur):
    h = hrefs(f, cur)
    items = ''.join('<a href="%s" hreflang="%s" lang="%s"%s>%s<span>%s</span><small>%s</small></a>'
                    % (h[k], k, k, ' class="on" aria-current="true"' if k == cur else '', FLAG[k], TITULO[k], ABR[k]) for k in ('es', 'gl', 'pt'))
    hdr = ('<details class="lang"><summary aria-label="Idioma: %s">%s<span>%s</span><svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5 6 7.5 9 4.5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></summary><div class="lang-menu">%s</div></details>'
           % (TITULO[cur], FLAG[cur], ABR[cur], items))
    fila = '<div class="lang-row">%s</div>' % items
    return hdr, fila, h

def poner_selector(s, f, cur):
    hdr, fila, h = selector(f, cur)
    s = s.replace('<span class="lang-slot"></span><!--/lang-->', '<span class="lang-slot">%s</span><!--/lang-->' % hdr, 1)
    s = s.replace('<span class="lang-slot m"></span><!--/lang-->', '<span class="lang-slot m">%s</span><!--/lang-->' % fila, 1)
    s = s.replace('</head>', ''.join('<link rel="alternate" hreflang="%s" href="%s">' % (k, h[k]) for k in ('es', 'gl', 'pt')) + '</head>', 1)
    return s

def leer_tsv(lang):
    fuente = {}
    p = os.path.join(DIR, 'fuente.tsv')
    for ln in open(p, encoding='utf-8'):
        i, t = ln.rstrip('\n').split('\t', 1); fuente[i] = t
    D = {}
    for fp in sorted(glob.glob(os.path.join(DIR, lang + '*.tsv'))):
        for ln in open(fp, encoding='utf-8'):
            ln = ln.rstrip('\n')
            if not ln or ln.startswith('#') or '\t' not in ln: continue
            i, t = ln.split('\t', 1)
            if i in fuente: D[fuente[i]] = t
    return D

def paginas():
    return sorted(f for f in glob.glob(os.path.join(BASE, '*.html')) if not os.path.basename(f).startswith('header-'))

def extraer():
    os.makedirs(DIR, exist_ok=True)
    p = os.path.join(DIR, 'fuente.tsv')
    viejo = {}
    if os.path.exists(p):
        for ln in open(p, encoding='utf-8'):
            i, t = ln.rstrip('\n').split('\t', 1); viejo[t] = int(i)
    orden = list(viejo)
    for fp in paginas():
        for t in unidades(open(fp, encoding='utf-8').read()):
            if t not in viejo and t not in orden: orden.append(t)
    n = max(viejo.values(), default=-1)
    with open(p, 'w', encoding='utf-8') as fh:
        for t in orden:
            if t not in viejo: n += 1; viejo[t] = n
            fh.write('%d\t%s\n' % (viejo[t], t))
    print(len(orden), 'textos ·', sum(len(t) for t in orden), 'caracteres')

def run():
    for k, (hl, loc, ab, nom, bk) in LANGS.items():
        D = leer_tsv(k); falta = set()
        os.makedirs(os.path.join(BASE, k), exist_ok=True)
        for fp in paginas():
            f = os.path.basename(fp)
            src = re.sub(r'<nav class="opt-bar".*?</nav>', '', open(fp, encoding='utf-8').read(), flags=re.S)  # el selector de portadas solo va en español
            s = traducir(src, D, k, falta)
            s = re.sub(r'(["\'(=\s,])assets/', r'\1../assets/', s)
            s = re.sub(r'(<meta property="og:url" content="[^"]*/)([^"/]*")', r'\g<1>%s/\2' % k, s, 1)
            s = s.replace('<html lang="es"', '<html lang="%s"' % hl, 1).replace('content="es_ES"', 'content="%s"' % loc)
            s = s.replace('lang=es&amp;country=es', 'lang=%s&amp;country=es' % bk).replace('lang=es&country=es', 'lang=%s&country=es' % bk)
            open(os.path.join(BASE, k, f), 'w', encoding='utf-8').write(poner_selector(s, f, k))
        json.dump(sorted(falta), open(os.path.join(DIR, '_faltan-%s.json' % k), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('%s: %d páginas · %d diccionario · %d sin traducir' % (k, len(paginas()), len(D), len(falta)))
    for fp in paginas():
        f = os.path.basename(fp)
        src = open(fp, encoding='utf-8').read()
        with open(fp, 'w', encoding='utf-8') as fh: fh.write(poner_selector(src, f, 'es'))

if __name__ == '__main__':
    extraer()
    if sys.argv[1:] != ['extraer']: run()
