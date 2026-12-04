"""Genera la web de NM Francy's (HTML estático multipágina).
Uso: python -X utf8 tools/build.py
Datos reales: data/booksy_servicios_raw.json (Booksy #164796, con variantId por servicio), data/resenas.json,
web actual, Instagram @peluquerianmfrancys y @bdbrowsthais, Google y Páxinas Galegas (ver docs/FUENTES.md)."""
import math, json, os, re, html, urllib.parse

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.chdir(RAIZ)
E = html.escape

# ------------------------------------------------------------------ datos del negocio
# Dirección pública de la web (GitHub Pages). Las vistas previas de WhatsApp necesitan URLs absolutas.
SITE = 'https://sefiro888.github.io/nm-francys/'
ASSET_V = '7'  # súbelo al cambiar CSS/JS para que los navegadores los recarguen
OG_V = 2  # súbelo al cambiar og.jpg para que WhatsApp no use la imagen vieja en caché

N = {
    'nombre': 'NM Francy’s', 'largo': 'Peluquería NM Francy’s',
    'dir': 'Calle San Luis, 44 (bajo)', 'cp': '15007 A Coruña', 'barrio': 'Los Mallos',
    'ref': 'Cerca de la Cafetería Ander',
    'tel': '660 854 871', 'tel_e164': '+34660854871', 'tel2': '646 522 000', 'tel2_e164': '+34646522000',
    'wa': '34660854871', 'mail': 'nmfrancys2025@gmail.com',
    'ig': 'https://www.instagram.com/peluquerianmfrancys/', 'ig_user': 'peluquerianmfrancys',
    'ig_thais': 'https://www.instagram.com/bdbrowsthais/',
    'fb': 'https://www.facebook.com/profile.php?id=61556623363679',
    'booksy': 'https://booksy.com/es-es/164796_nm-francys_cejas-y-pestanas_60813_a-coruna',
    'widget': 'https://booksy.com/widget-2021/index.html?id=164796&businessId=&appointmentUid=&lang=es&country=es&mode=inline&theme=default',
    'lat': 43.35418, 'lng': -8.41112,
    'maps': 'https://www.google.com/maps/search/?api=1&query=Peluquer%C3%ADa+NM+Francy%E2%80%99s+Calle+San+Luis+44+A+Coru%C3%B1a',
}
HORARIO = [('Lunes', 1, '10:00 – 20:00'), ('Martes', 2, '10:00 – 20:00'), ('Miércoles', 3, '10:00 – 20:00'), ('Jueves', 4, '10:00 – 20:00'),
           ('Viernes', 5, '10:00 – 20:00'), ('Sábado', 6, '10:00 – 17:00'), ('Domingo', 0, '12:00 – 17:00')]
RES = json.load(open('data/resenas.json', encoding='utf-8'))
RAW = json.load(open('data/booksy_servicios_raw.json', encoding='utf-8'))
B = {s['name'].strip(): s for s in RAW}

def wa_link(txt):
    return 'https://wa.me/%s?text=%s' % (N['wa'], urllib.parse.quote(txt))

def dur(m):
    if not m: return ''
    h, mm = divmod(int(m), 60)
    return (f'{h} h' if h else '') + (' ' if h and mm else '') + (f'{mm} min' if mm else '')

def precio(p):
    p = (p or '').replace('\xa0', ' ').replace(',00', '').replace(' €', '')
    return p

# ------------------------------------------------------------------ carta (Booksy + servicios que se consultan)
# cada servicio: n (nombre mostrado), b (nombre en Booksy), d (descripción), k (palabras clave), o bien wa=True
CARTA = [
 ('alisados', 'Alisados y tratamientos', 'alisados.html', [
   {'b': 'Alisado Brasileño', 'n': 'Alisado brasileño', 'd': 'Nuestra especialidad: alisa, elimina el encrespamiento y aporta brillo, con un acabado natural, sedoso y duradero. El precio depende del largo.', 'k': 'keratina queratina liso encrespamiento frizz', 'pop': 1},
   {'b': 'Alisado orgánico', 'n': 'Alisado orgánico', 'd': 'Alisado con fórmula orgánica para un liso pulido y manejable que respeta la fibra capilar. Elige tu largo al reservar.', 'k': 'organico liso sin formol', 'pop': 1},
   {'b': 'Hidratación con ozono', 'n': 'Hidratación con ozono', 'd': 'Hidratación profunda con ozono para devolver suavidad, brillo y vitalidad. Con o sin peinado.', 'k': 'hidratacion tratamiento ozono brillo'},
   {'wa': 1, 'n': 'Queratina brasileña', 'd': 'Repara, hidrata y fortalece el cabello seco, dañado o tratado químicamente. Te damos precio según largo y estado del pelo.', 'k': 'keratina'},
   {'wa': 1, 'n': 'Botox capilar', 'd': 'Tratamiento reconstructor para cabello castigado: nutre, sella la cutícula y reduce el volumen sin alisar del todo.', 'k': 'botox'},
   {'wa': 1, 'n': 'Plástica capilar y antiencrespamiento', 'd': 'Técnicas brasileñas para domar el frizz y facilitar el peinado diario. Te aconsejamos la más adecuada para tu pelo.', 'k': 'plastica antifrizz'},
 ]),
 ('color', 'Color, mechas y rubios', 'color.html', [
   {'b': 'Mechas precio mínimo (consultar tamaño del pelo)', 'n': 'Mechas', 'd': 'Rubios luminosos, babylights y morenas iluminadas hechas a mano. Precio mínimo: se confirma según el largo y la cantidad de pelo.', 'k': 'rubio rubia balayage babylights morena iluminada canas', 'pop': 1},
   {'b': 'Tinte de raíces convencional + lavado', 'n': 'Tinte de raíces + lavado', 'd': 'Retoque de raíz con tinte convencional para cubrir canas y unificar el color.', 'k': 'tinte canas raiz color'},
   {'b': 'Tinte de raíces sin amoniaco + lavado', 'n': 'Tinte de raíces sin amoniaco + lavado', 'd': 'La misma cobertura con una fórmula sin amoniaco, más suave con el cuero cabelludo.', 'k': 'tinte sin amoniaco canas'},
   {'wa': 1, 'n': 'Corrección de color', 'd': 'Recuperamos el tono que buscas cuando el color no ha salido como esperabas. Valoración previa sin compromiso.', 'k': 'correccion'},
   {'wa': 1, 'n': 'Cobrizos, rojizos y color fantasía', 'd': 'Del cobrizo más intenso al rosa fantasía: color con brillo y cuidado del cabello.', 'k': 'cobrizo ruivo rojo fantasia rosa'},
 ]),
 ('cortes', 'Cortes, lavado y peinado', 'cortes.html', [
   {'b': 'Corte', 'n': 'Corte', 'd': 'Corte de mujer en seco, con lavado o con lavado y peinado. Cortes modernos y clásicos adaptados a ti.', 'k': 'corte pelo bob melena flequillo', 'pop': 1},
   {'b': 'Lavar', 'n': 'Lavar y peinar', 'd': 'Lavado y peinado según el largo de tu pelo: corto, medio o largo.', 'k': 'peinado lavado secado brushing'},
   {'wa': 1, 'n': 'Corte de caballero e infantil', 'd': 'Somos peluquería unisex: cortes de caballero y para los más pequeños de la casa.', 'k': 'hombre caballero niño infantil'},
   {'wa': 1, 'n': 'Peinados para eventos', 'd': 'Ondas, recogidos y peinados para bodas, comuniones y celebraciones.', 'k': 'recogido boda evento ondas'},
   {'wa': 1, 'n': 'Extensiones de cabello', 'd': 'Extensiones de cabello natural para ganar largo y volumen con un resultado natural.', 'k': 'extensiones megahair'},
 ]),
 ('unas', 'Uñas · manicura y pedicura', 'unas.html', [
   {'b': 'Manicura completa', 'n': 'Manicura completa', 'd': 'Manicura con cutículas perfectas: sin pintar, con esmalte normal, semipermanente o con refuerzo de Rubber/Builder Gel.', 'k': 'manicura semipermanente esmalte rubber builder', 'pop': 1},
   {'b': 'Pedicura', 'n': 'Pedicura', 'd': 'Pies suaves e hidratados: sin pintar, spa de pies, esmalte normal o semipermanente.', 'k': 'pedicura pies spa semipermanente', 'pop': 1},
   {'b': 'Soft Gel', 'n': 'Uñas Soft Gel', 'd': 'Extensión de uñas con Soft Gel: ligeras, resistentes y con un acabado natural.', 'k': 'gel extension softgel'},
   {'b': 'Mantenimiento de soft gel', 'n': 'Mantenimiento de Soft Gel', 'd': 'Sujeto a valoración previa: al llegar se evalúa el estado de las uñas y del producto para decidir si es posible el mantenimiento o hace falta una nueva aplicación.', 'k': 'relleno mantenimiento gel'},
   {'b': 'Retirada semipermanente', 'n': 'Retirada', 'd': 'Retirada segura de semipermanente o de uñas acrílicas.', 'k': 'quitar retirar acrilico'},
   {'wa': 1, 'n': 'Gel, acrílico, acrygel y polygel', 'd': 'Uñas esculpidas y decoración sencilla de uñas. Consulta diseños y precio.', 'k': 'acrilico acrygel polygel decoracion'},
 ]),
 ('cejas', 'Cejas y pestañas', 'cejas-y-pestanas.html', [
   {'b': 'Mirada Perfecta', 'n': 'Combo Mirada Perfecta', 'd': 'Laminado de cejas + lifting de pestañas en una sola cita. Por separado: 75 €.', 'k': 'combo laminado lifting oferta', 'pop': 1, 'antes': '75'},
   {'b': 'Depilación de cejas', 'n': 'Depilación de cejas', 'd': 'Diseño y depilación de cejas para enmarcar tu mirada.', 'k': 'cejas diseño depilar'},
   {'b': 'Laminado de cejas', 'n': 'Laminado de cejas', 'd': 'Alinea y fija los vellos para unas cejas más voluminosas y definidas.', 'k': 'laminado brow lamination', 'pop': 1},
   {'b': 'Mantenimiento Laminado', 'n': 'Mantenimiento de laminado', 'd': 'Entre 4 y 5 semanas después del laminado: reconstrucción e hidratación, depilación y diseño, y tinte. No incluye un nuevo laminado.', 'k': 'retoque laminado'},
   {'b': 'Lifting de pestañas + tratamiento + tinte', 'n': 'Lifting de pestañas + tratamiento + tinte', 'd': 'Eleva y curva tus pestañas naturales para una mirada más abierta y elegante.', 'k': 'lifting pestañas tinte', 'pop': 1},
   {'b': 'Retoque Lifting · Tinte + Tratamiento', 'n': 'Retoque de lifting · tinte + tratamiento', 'd': 'Para clientas con lifting reciente (dentro de las 6 semanas): repaso del tinte y tratamiento de reconstrucción e hidratación. No repite el lifting.', 'k': 'retoque lifting'},
   {'b': 'Clásicas 1:1', 'n': 'Extensiones de pestañas clásicas 1:1', 'd': 'Pelo a pelo, para una mirada natural.', 'k': 'extensiones pestañas pelo a pelo'},
   {'b': 'Volumen Brasileño', 'n': 'Volumen brasileño', 'd': 'Mirada ligera y encantadora.', 'k': 'extensiones volumen'},
   {'b': 'Volumen Egipcio', 'n': 'Volumen egipcio', 'd': 'Efecto más definido y sofisticado.', 'k': 'extensiones volumen'},
   {'b': 'Volumen Ruso (5D,6D…)', 'n': 'Volumen ruso (5D, 6D…)', 'd': 'Máxima densidad y dramatismo.', 'k': 'extensiones volumen ruso'},
   {'b': 'Efecto Fox Eyes', 'n': 'Efecto Fox Eyes', 'd': 'Mirada rasgada y elevada hacia el exterior.', 'k': 'extensiones fox'},
   {'b': 'Efecto mojado / Kim K', 'n': 'Efecto mojado / Kim K', 'd': 'Puntas definidas con efecto «wet look».', 'k': 'extensiones kim k mojado'},
   {'b': 'Relleno de pestañas', 'n': 'Relleno de pestañas', 'd': 'Mantenimiento si conservas al menos un 40 % de las extensiones; se valora antes del servicio.', 'k': 'relleno pestañas'},
   {'b': 'Retirada de Pestañas', 'n': 'Retirada de pestañas', 'd': 'Retirada segura sin dañar las pestañas naturales.', 'k': 'quitar extensiones'},
 ]),
 ('facial', 'Facial y depilación', 'facial-y-depilacion.html', [
   {'b': 'Limpieza Facial Básica', 'n': 'Limpieza facial básica', 'd': 'Higienización, exfoliación suave, vaporización, extracción ligera, máscara calmante o hidratante y crema final. Piel limpia, fresca y equilibrada.', 'k': 'limpieza cutis piel', 'pop': 1},
   {'b': 'Limpieza Facial Profunda', 'n': 'Limpieza facial profunda', 'd': 'Higienización profunda, exfoliación profesional, vapor con apertura de poros, extracción completa, alta frecuencia, máscara personalizada y crema tratante.', 'k': 'limpieza profunda puntos negros alta frecuencia'},
   {'b': 'Labio superior', 'n': 'Labio superior', 'd': 'Con cera.', 'k': 'depilacion bigote cera'},
   {'b': 'Rostro completo', 'n': 'Rostro completo', 'd': 'Labio superior, mentón, mejillas y zonas necesarias.', 'k': 'depilacion cara'},
   {'b': 'Axilas', 'n': 'Axilas', 'd': 'Depilación completa de ambas axilas.', 'k': 'depilacion'},
   {'b': 'Brazos completos', 'n': 'Brazos completos', 'd': 'Depilación con cera.', 'k': 'depilacion'},
   {'b': 'Medias Piernas', 'n': 'Medias piernas', 'd': 'Acabado suave y duradero.', 'k': 'depilacion piernas'},
   {'b': 'Piernas Completas', 'n': 'Piernas completas', 'd': 'Piel más suave y limpia.', 'k': 'depilacion piernas'},
   {'b': 'Ingles(bikini - solo laterales)', 'n': 'Ingles · bikini (laterales)', 'd': 'Depilación de la zona del bikini.', 'k': 'depilacion ingles'},
   {'b': 'Ingles Completo (todo)', 'n': 'Ingles completo · brasileña', 'd': 'Depilación íntima completa con acabado suave.', 'k': 'depilacion brasileña integral'},
   {'wa': 1, 'n': 'Depilación con hilo', 'd': 'Cejas, labio y rostro con la precisión del hilo.', 'k': 'hilo'},
 ]),
 ('masajes', 'Masajes', 'masajes.html', [
   {'wa': 1, 'n': 'Masaje descontracturante', 'd': 'Alivia tensiones y contracturas de espalda, cuello y hombros.', 'k': 'masaje espalda contractura', 'pop': 1},
   {'wa': 1, 'n': 'Masaje relajante', 'd': 'Una pausa para desconectar y mejorar la circulación.', 'k': 'masaje relax'},
   {'wa': 1, 'n': 'Masaje adelgazante', 'd': 'Técnicas manuales brasileñas que ayudan a moldear y activar la circulación.', 'k': 'masaje reductor modelador drenaje'},
   {'wa': 1, 'n': 'Masaje craneofacial', 'd': 'Revitaliza la piel del rostro, mejora la circulación y relaja la mirada.', 'k': 'masaje facial craneal'},
   {'wa': 1, 'n': 'Masaje de piernas', 'd': 'Piernas ligeras y descansadas.', 'k': 'masaje piernas cansadas'},
 ]),
]
CAT = {c[0]: c for c in CARTA}

def variantes(it):
    s = B[it['b']]
    out = []
    for v in s['variants']:
        out.append({'id': v['id'], 'l': v['label'] or '', 'p': precio(v['price']), 'd': dur(v['dur'])})
    if it['b'] in ('Alisado orgánico',):
        orden = {'Pelo corto': 0, 'Pelo medio': 1, 'Pelo largo': 2}
        out.sort(key=lambda x: orden.get(x['l'], 9))
    return out

def desde(it):
    vs = variantes(it)
    return min(int(v['p']) for v in vs)

def min_cat(key):
    m = [desde(i) for i in CAT[key][3] if not i.get('wa')]
    return min(m) if m else None

def n_servicios():
    return sum(len(variantes(i)) for c in CARTA for i in c[3] if not i.get('wa'))

# ------------------------------------------------------------------ iconos
IC = {
 'wa': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.4-1.5-.9-.8-1.5-1.8-1.6-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>',
 'ig': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
 'fb': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 8h3V4h-3c-2.8 0-4 1.8-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.7-.6z"/></svg>',
 'tel': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 'clock': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
 'cal': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
 'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
 'x': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
 'down': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
 'coffee': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 9h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM17 10h1.5a2.5 2.5 0 0 1 0 5H17M8 3v3M12 3v3"/></svg>',
 'shield': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
 'card': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/></svg>',
 'globe': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9S14.5 18.3 12 21c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>',
 'spark': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/></svg>',
 'gift': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="8" width="18" height="13" rx="1"/><path d="M3 12h18M12 8v13M12 8S10.5 3 8 3.5 7 8 12 8zm0 0s1.5-5 4-4.5S17 8 12 8z"/></svg>',
 'heart': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 20s-7-4.4-9-9a4.8 4.8 0 0 1 9-3 4.8 4.8 0 0 1 9 3c-2 4.6-9 9-9 9z"/></svg>',
 'leaf': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 19C5 9 11 4 20 4c0 9-5 15-15 15zM5 19l8-8"/></svg>',
 'scis': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/></svg>',
 'drop': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11Z"/><path d="M9 14.5a3 3 0 0 0 3 3"/></svg>',
 'palette': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18c1.4 0 2-.9 2-1.8s-1-1.6-1-2.6 1-1.6 2-1.6h2.2A3.8 3.8 0 0 0 21 11.2C21 6.7 17 3 12 3Z"/><circle cx="7.5" cy="11" r="1.1"/><circle cx="10" cy="7" r="1.1"/><circle cx="15" cy="7.4" r="1.1"/></svg>',
 'polish': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="6.5" y="10" width="11" height="11" rx="2.5"/><path d="M10 10V6.5h4V10M11 6.5V3h2v3.5M9.5 15h5"/></svg>',
 'eye': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/><path d="M5 6.5 6.5 8M12 3.5v2M19 6.5 17.5 8"/></svg>',
 'lotus': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 20c-4.2 0-8-2.2-9-6.2 3.2 0 6.2 1.3 9 4.2 2.8-2.9 5.8-4.2 9-4.2-1 4-4.8 6.2-9 6.2Z"/><path d="M12 18c-2-2.2-3-5-3-8.5 1.3.7 2.4 1.8 3 3.2.6-1.4 1.7-2.5 3-3.2 0 3.5-1 6.3-3 8.5Z"/></svg>',
 'bolt': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/></svg>',
 'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'left': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="20" height="20" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>',
 'right': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="20" height="20" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
}

# ------------------------------------------------------------------ piezas comunes
ESPEC = [  # clave, título, subtítulo, página, imagen, número
 ('alisados', 'Alisados', 'Brasileño, orgánico, queratina y botox', 'alisados.html', 'cobrizo-liso'),
 ('color', 'Color y rubios', 'Mechas, rubios y morenas iluminadas', 'color.html', 'rubio-platino'),
 ('cortes', 'Cortes y peinados', 'Mujer, caballero e infantil', 'cortes.html', 'corte-morena-ondas'),
 ('unas', 'Uñas', 'Manicura, pedicura y Soft Gel', 'unas.html', 'unas-rosa'),
 ('cejas', 'Cejas y pestañas', 'Laminado, lifting y extensiones', 'cejas-y-pestanas.html', 'cejas-laminado-1'),
 ('facial', 'Facial y depilación', 'Limpiezas de piel, cera e hilo', 'facial-y-depilacion.html', 'facial-collage'),
 ('masajes', 'Masajes', 'Descontracturante, relajante y más', 'masajes.html', 'cabina-masaje'),
]

def bk_btn(serv, var='', info='', cls='btn btn--sm', txt='Reservar'):
    href = N['booksy'] + ('?do=open-widget&variantId=%s' % var if var else '')
    return f'<a class="{cls}" href="{E(href)}" target="_blank" rel="noopener" data-bk data-serv="{E(serv)}" data-var="{var}" data-info="{E(info)}">{IC["cal"] if "btn--sm" not in cls else ""}{txt}</a>'

def head(title, desc, path, extra_ld=''):
    ld = {
        '@context': 'https://schema.org', '@type': 'HairSalon', 'name': N['largo'], 'image': SITE + 'assets/img/og.jpg',
        'telephone': N['tel_e164'], 'email': N['mail'], 'priceRange': '5 € – 90 €',
        'address': {'@type': 'PostalAddress', 'streetAddress': 'Calle San Luis, 44, bajo', 'postalCode': '15007', 'addressLocality': 'A Coruña', 'addressRegion': 'Galicia', 'addressCountry': 'ES'},
        'geo': {'@type': 'GeoCoordinates', 'latitude': N['lat'], 'longitude': N['lng']},
        'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': 4.8, 'reviewCount': 61},
        'sameAs': [N['ig'], N['fb'], N['booksy']],
        'openingHoursSpecification': [
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], 'opens': '10:00', 'closes': '20:00'},
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Saturday', 'opens': '10:00', 'closes': '17:00'},
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Sunday', 'opens': '12:00', 'closes': '17:00'}],
    }
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#E9DBD0">
<meta property="og:type" content="website"><meta property="og:site_name" content="NM Francy’s · Peluquería unisex"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{'' if path == 'index.html' else path}"><meta property="og:locale" content="es_ES">
<meta property="og:image" content="{SITE}assets/img/og.jpg?v={OG_V}"><meta property="og:image:secure_url" content="{SITE}assets/img/og.jpg?v={OG_V}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Logo de NM Francy’s, peluquería unisex y estética en A Coruña">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{SITE}assets/img/og.jpg?v={OG_V}">
<link rel="icon" href="assets/img/favicon.png"><link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/cormorantgaramond-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/nm.css">
<link rel="stylesheet" href="assets/css/nm-vivo.css">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..500&family=Manrope:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="assets/css/nm-plus.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{extra_ld}
</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
'''

TICKER = ['Técnica brasileña en Los Mallos', '4,8 ★ en Google · 61 reseñas', 'Alisado brasileño desde 60 €', 'Combo Mirada Perfecta 50 €',
          'Reserva online las 24 horas', 'Manicura desde 10 €', 'Café, té y chocolatitos mientras esperas', '5,0 ★ en Booksy']

def header(cur):
    mega = ''.join(f'<a href="{p}" style="--i:{i}"><span class="mg-img"><img src="assets/img/{img}.webp" alt="" loading="lazy" width="300" height="225"></span><span class="mg-t">{t}<small>{s}</small></span>'
                   f'<em class="mg-from">{"desde " + str(min_cat(k)) + " €" if min_cat(k) else "a medida"}</em></a>' for i, (k, t, s, p, img) in enumerate(ESPEC))
    mega += f'<a class="mega-all" href="servicios.html" style="--i:7"><span class="mg-t">Carta completa<small>{n_servicios()} opciones con precio y duración</small></span><span class="mg-go">{IC["arrow"]}</span></a>'
    feat = (f'<div class="mega-feat"><img class="mf-wm" src="assets/deco/a-balayage.webp" alt=""><span class="eyebrow" style="color:var(--blush)">Lo más reservado</span>'
            f'<b class="mf-t">Alisado <em>brasileño</em></b><p>Liso, brillo y adiós al frizz, con la técnica de la casa.</p>'
            f'<div class="mf-r"><span>4,8 ★<small>Google</small></span><span>5,0 ★<small>Booksy</small></span></div>'
            f'<a class="btn btn--sm btn--gold" href="alisados.html">Descubrir</a></div>')
    def a(href, txt):
        return f'<a href="{href}"{" aria-current=\"page\"" if cur == href else ""}><span>{txt}</span></a>'
    msub = ''.join(f'<a href="{p}"><img src="assets/img/{img}.webp" alt="" loading="lazy">{t}</a>' for k, t, s, p, img in ESPEC)
    tick = ''.join(f'<span>{BF_MINI}{x}</span>' for x in TICKER * 2)
    return f'''<div class="splash" aria-hidden="true"><div class="sp-in">{butterflies(2, 'sp-bf')}<img src="assets/img/logo-negro.png" alt=""><div class="sp-line"></div><p>Tu belleza · nuestro arte</p></div></div>
<div class="top-bar"><div class="wrap"><span class="status" data-status><i></i><span>Con cita previa</span></span>
<div class="tb-tick" aria-hidden="true"><div class="tt">{tick}</div></div>
<div class="tb-r"><a href="tel:{N['tel_e164']}">{IC['tel']}{N['tel']}</a><a href="{N['ig']}" target="_blank" rel="noopener" aria-label="Instagram">{IC['ig']}</a><a href="{N['fb']}" target="_blank" rel="noopener" aria-label="Facebook">{IC['fb']}</a></div></div></div>
<header class="hdr"><div class="wrap">
<a class="brand" href="index.html" aria-label="NM Francy’s, inicio"><span class="brand-mk"><svg class="ring" viewBox="0 0 100 100" aria-hidden="true"><defs><path id="brand-c" d="M50,50 m-40,0 a40,40 0 1,1 80,0 a40,40 0 1,1 -80,0"/></defs><text><textPath href="#brand-c">peluquería · estética · a coruña · </textPath></text></svg><img src="assets/img/mono-negro.png" alt="" width="64" height="56"></span><span><b>NM Francy’s</b><small>Peluquería unisex · A Coruña</small></span></a>
<nav class="nav" aria-label="Principal">{a('index.html', 'Inicio')}<div class="dd"><button aria-expanded="false" aria-haspopup="true"><span>Servicios</span> {IC['down']}</button><div class="mega">{feat}<div class="mega-grid">{mega}</div></div></div>{a('servicios.html', 'Precios')}{a('el-salon.html', 'El salón')}{a('galeria.html', 'Galería')}{a('opiniones.html', 'Opiniones')}{a('contacto.html', 'Contacto')}</nav>
<div class="hdr-cta"><span class="lang-slot"></span><!--/lang--><a class="hdr-ic hdr-wa" href="{wa_link('Hola NM Francy’s, quería información sobre…')}" target="_blank" rel="noopener" aria-label="WhatsApp">{IC['wa']}</a><a class="hdr-ic" href="tel:{N['tel_e164']}" aria-label="Llamar al {N['tel']}">{IC['tel']}</a>{bk_btn('', cls='btn btn--sm btn--hdr', txt='Reservar cita')}<button class="burger" aria-label="Abrir menú" aria-expanded="false"><span></span></button></div>
</div><span class="hdr-prog" aria-hidden="true"></span></header>
<div class="m-menu" role="dialog" aria-label="Menú"><img class="mm-wm" src="assets/deco/a-monstera.webp" alt="">{butterflies(2, 'mm-bf')}<span class="lang-slot m"></span><!--/lang--><nav><a href="index.html">Inicio</a><a href="servicios.html">Servicios y precios <small>{n_servicios()}</small></a><div class="m-sub">{msub}</div><a href="el-salon.html">El salón y el equipo</a><a href="galeria.html">Galería</a><a href="opiniones.html">Opiniones <small>4,8 ★</small></a><a href="reservar.html">Reservar online</a><a href="contacto.html">Contacto</a></nav>
<div class="btns">{bk_btn('', cls='btn btn--gold', txt='Reservar cita')}<a class="btn btn--wa" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener">{IC['wa']}WhatsApp</a></div>
<p style="margin-top:22px;font-size:.85rem;color:#a8978c">{N['dir']} · {N['cp']}<br><a href="tel:{N['tel_e164']}">{N['tel']}</a> · <a href="tel:{N['tel2_e164']}">{N['tel2']}</a></p></div>
<main id="main">
'''

def footer():
    h = ''.join(f'<tr data-d="{d}"><td>{n}</td><td>{t}</td></tr>' for n, d, t in HORARIO)
    sp = ''.join(f'<a href="{p}">{t}</a>' for k, t, s, p, img in ESPEC)
    return f'''</main>
<footer class="ftr">{wave('wave-top')}<img class="wm wm-f" src="assets/deco/a-colibri-bandera.webp" alt="" aria-hidden="true" loading="lazy"><span class="ftr-word" aria-hidden="true">NM Francy’s</span><div class="wrap"><div class="grid">
<div><img class="logo-f" src="assets/img/logo-crema.png" alt="NM Francy’s · Peluquería unisex"><p>Peluquería unisex y estética con técnicas brasileñas en el barrio de {N['barrio']}, A Coruña. Alisados, color, uñas, cejas, pestañas, facial, depilación y masajes.</p>
<div class="soc"><a href="{N['ig']}" target="_blank" rel="noopener" aria-label="Instagram">{IC['ig']}</a><a href="{N['fb']}" target="_blank" rel="noopener" aria-label="Facebook">{IC['fb']}</a><a href="{wa_link('Hola NM Francy’s')}" target="_blank" rel="noopener" aria-label="WhatsApp">{IC['wa']}</a></div></div>
<div><h4>Servicios</h4>{sp}<a href="servicios.html">Todos los precios</a></div>
<div><h4>El salón</h4><a href="el-salon.html">Nuestra historia</a><a href="el-salon.html#equipo">Equipo</a><a href="galeria.html">Galería</a><a href="opiniones.html">Opiniones</a><a href="reservar.html">Reservar online</a><a href="contacto.html">Contacto</a></div>
<div><h4>Visítanos</h4><p style="margin:0 0 10px">{N['dir']}<br>{N['cp']} · {N['ref']}</p><p style="margin:0 0 12px"><a href="tel:{N['tel_e164']}" style="display:inline">{N['tel']}</a> · <a href="tel:{N['tel2_e164']}" style="display:inline">{N['tel2']}</a><br><a href="mailto:{N['mail']}" style="display:inline">{N['mail']}</a></p><table class="hours" style="color:#a8978c">{h}</table></div>
</div>
<div class="bottom"><span>© 2026 {N['largo']} · Ana Francisca dos Santos</span><span><a href="aviso-legal.html">Aviso legal y privacidad</a> · Reservas gestionadas con Booksy</span></div></div></footer>
<div class="fab"><a class="f-ig" href="{N['ig']}" target="_blank" rel="noopener" aria-label="Instagram @{N['ig_user']}">{IC['ig']}</a><a class="f-wa" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp">{IC['wa']}<span class="bubble">¡Hola! ¿Te ayudamos con tu cita? 💬</span></a></div>
<nav class="m-bar" aria-label="Accesos directos"><a class="mb mb-wa" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener"><i>{IC['wa']}</i><span>WhatsApp</span></a><a class="mb mb-ig" href="{N['ig']}" target="_blank" rel="noopener"><i>{IC['ig']}</i><span>Instagram</span></a>{bk_btn('', cls='mb mb-bk', txt='<span>Reservar</span>')}<a class="mb mb-map" href="{N['maps']}" target="_blank" rel="noopener"><i>{IC['pin']}</i><span>Cómo llegar</span></a><a class="mb mb-tel" href="tel:{N['tel_e164']}"><i>{IC['tel']}</i><span>Llamar</span></a></nav>
<div class="bk-modal" id="bk-modal" hidden role="dialog" aria-modal="true" aria-label="Reserva tu cita">
<div class="bk-modal__bg" data-bk-close></div>
<div class="bk-modal__box"><div class="bk-modal__hd"><img src="assets/img/mono-negro.png" alt=""><div><b data-bk-serv>Reserva tu cita</b><small data-bk-info>Elige servicio, profesional, día y hora</small></div><button class="bk-modal__x" data-bk-close aria-label="Cerrar">{IC['x']}</button></div>
<div class="bk-modal__body"><div class="bk-load"><img src="assets/img/mono-oro.png" alt=""><span>Abriendo la agenda en tiempo real…</span></div><iframe title="Agenda de reservas de NM Francy’s" data-src="{E(N['widget'])}" allow="payment"></iframe></div>
<div class="bk-modal__ft"><span>Agenda oficial · confirmación inmediata por SMS/e-mail</span><a href="{N['booksy']}" target="_blank" rel="noopener">Abrir en Booksy</a></div></div></div>
<div class="lb" id="lb" hidden><button class="x" aria-label="Cerrar">✕</button><button class="pv" aria-label="Anterior">‹</button><img alt=""><button class="nx" aria-label="Siguiente">›</button><p></p></div>
<script src="assets/js/nm.js" defer></script>
</body></html>'''

def page_hero(eyebrow, h1, lead, img, crumbs, facts='', btns='', word='', deco=('a-ipe', 'a-orquidea'), img2=None, chip='', seal_c='4,8★'):
    cr = '<a href="index.html">Inicio</a><span>/</span>' + crumbs
    art = ''
    if img:
        sm = f'<div class="ph-img sm"><img src="assets/img/{img2}.webp" alt="" loading="lazy"></div>' if img2 else ''
        ch = f'<span class="chip-float c1">{chip}</span>' if chip else ''
        art = (f'<div class="ph-art" data-tilt><span class="ph-ring"></span><div class="ph-img main"><img src="assets/img/{img}.webp" alt="" fetchpriority="high"></div>{sm}'
               f'{seal("NM Francy’s · " + (word or "A Coruña") + " · técnica brasileña · ", seal_c)}{ch}</div>')
    return f'''<section class="ph{'' if img else ' ph--plain'}"><div class="ph-bg" aria-hidden="true"><div class="blobs"><i></i><i></i><i></i></div><span class="bigword">{word}</span>{wm(deco[0], 'wm-ph1', .22)}{wm(deco[1], 'wm-ph2', .1)}{butterflies(3)}{sparkles(8)}</div>
<div class="wrap"><div class="ph-txt"><nav class="crumbs" aria-label="Migas">{cr}</nav><span class="eyebrow">{eyebrow}</span><h1 class="ph-h1">{h1}</h1><p class="lead">{lead}</p>{btns}{('<div class="facts">' + facts + '</div>') if facts else ''}</div>{art}</div>{wave()}</section>'''

# ------------------------------------------------------------------ decoración viva
_BF_PATHS = ('<g class="wl"><path d="M20 16C14 4 4 0 2 6C0 12 8 16 20 16Z"/><path d="M20 16C12 18 4 22 6 28C8 32 16 26 20 16Z"/></g>'
             '<g class="wr"><path d="M20 16C26 4 36 0 38 6C40 12 32 16 20 16Z"/><path d="M20 16C28 18 36 22 34 28C32 32 24 26 20 16Z"/></g>')
BF_MINI = f'<svg class="bf-mini" viewBox="0 0 40 32" aria-hidden="true">{_BF_PATHS}</svg>'
_SEQ = [0]
def _r(a, b):
    _SEQ[0] += 1
    v = (math.sin(_SEQ[0] * 12.9898) * 43758.5453) % 1
    return round(a + (b - a) * v, 2)

def butterflies(n=3, cls=''):
    return ''  # quitadas a petición de la clienta (antes: mariposas que volaban por la web)
    cols = ['#C98F7A', '#D6A65E', '#B9837A', '#E2A9A0', '#A97B5A']
    out = ''
    for i in range(n):
        out += (f'<span class="bf {cls}" style="--x:{_r(4, 88)}%;--y:{_r(8, 78)}%;--s:{_r(.7, 1.25)};--d:{_r(16, 28)}s;--dl:-{_r(0, 20)}s;--c:{cols[(_SEQ[0] + i) % len(cols)]}">'
                f'<svg viewBox="0 0 40 32" aria-hidden="true">{_BF_PATHS}<path class="bd" d="M20 9v15"/></svg></span>')
    return out

def sparkles(n=6):
    return ''.join(f'<i class="spk" style="--x:{_r(2, 96)}%;--y:{_r(4, 92)}%;--z:{_r(.5, 1.3)};--d:{_r(2.4, 5)}s;--dl:-{_r(0, 5)}s"></i>' for _ in range(n))

def wave(cls=''):
    return f'<svg class="wave {cls}" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 52C180 18 330 12 520 40S880 92 1080 58 1340 8 1440 30V90H0Z"/></svg>'

def seal(txt, center='4,8★'):
    _SEQ[0] += 1
    uid = f'sl{_SEQ[0]}'
    return (f'<div class="seal" aria-hidden="true"><svg viewBox="0 0 120 120"><defs><path id="{uid}" d="M60,60 m-45,0 a45,45 0 1,1 90,0 a45,45 0 1,1 -90,0"/></defs>'
            f'<text><textPath href="#{uid}">{E(txt)}</textPath></text></svg><b>{center}</b></div>')

def wm(name, cls='', par=.15):
    return f'<img class="wm {cls}" src="assets/deco/{name}.webp" alt="" aria-hidden="true" loading="lazy" data-par="{par}">'

DECO = {
 'index.html': ['a-monstera', 'a-balayage', 'a-maracuya', 'a-orquidea', 'a-helecho', 'a-tijeras', 'a-mano', 'a-ipe', 'a-laurel', 'a-gota', 'a-colibri', 'a-mirada', 'a-bandera', 'a-perfil'],
 'servicios.html': ['a-laurel', 'a-tijeras', 'a-monstera', 'a-balayage'],
 'alisados.html': ['a-ondas', 'a-bandera', 'a-gota', 'a-helecho', 'a-peine', 'a-ipe', 'a-orquidea'],
 'color.html': ['a-balayage', 'a-ipe', 'a-ondas', 'a-maracuya', 'a-monstera', 'a-helecho'],
 'cortes.html': ['a-tijeras', 'a-helecho', 'a-peine', 'a-monstera', 'a-ondas', 'a-laurel'],
 'unas.html': ['a-mano', 'a-maracuya', 'a-orquidea', 'a-ipe', 'a-monstera', 'a-colibri', 'a-helecho'],
 'cejas-y-pestanas.html': ['a-mirada', 'a-colibri', 'a-perfil', 'a-orquidea', 'a-helecho', 'a-laurel', 'a-maracuya'],
 'facial-y-depilacion.html': ['a-perfil', 'a-agua', 'a-orquidea', 'a-gota', 'a-helecho', 'a-monstera'],
 'masajes.html': ['a-agua', 'a-monstera', 'a-gota', 'a-orquidea', 'a-helecho', 'a-maracuya'],
 'el-salon.html': ['a-colibri-bandera', 'a-monstera', 'a-ipe', 'a-laurel', 'a-maracuya', 'a-helecho'],
 'galeria.html': ['a-maracuya', 'a-mano', 'a-balayage'],
 'opiniones.html': ['a-laurel', 'a-colibri'],
 'reservar.html': ['a-ipe', 'a-orquidea', 'a-monstera'],
 'contacto.html': ['a-colibri', 'a-helecho', 'a-ipe', 'a-monstera'],
 'aviso-legal.html': ['a-agua'],
}

def decorar(name, content):
    lst = DECO.get(name, ['a-ipe', 'a-orquidea'])
    cnt = [0]
    def sub(m):
        i = cnt[0]; cnt[0] += 1
        side = 'wm-r' if i % 2 == 0 else 'wm-l'
        extra = butterflies(2) if i % 3 == 1 else ''
        return m.group(0) + wm(lst[i % len(lst)], side, .12 + (i % 3) * .05) + extra
    return re.sub(r'<section class="(?:sec|cta)[^"]*"[^>]*>', sub, content)

def cta(t='Tu próxima cita, <em>a un clic</em>', p='Reserva online en la agenda real del salón o escríbenos por WhatsApp. Te esperamos en la calle San Luis, 44.'):
    return f'''<section class="cta"><div class="ph-bg" aria-hidden="true"><div class="blobs"><i></i><i></i><i></i></div><span class="bigword">Reserva</span>{butterflies(3)}{sparkles(12)}</div><img class="mono-bg" src="assets/img/mono-crema.png" alt=""><div class="wrap"><span class="eyebrow c" style="color:var(--blush)">NM Francy’s · A Coruña</span><h2>{t}</h2><p class="lead" style="margin-inline:auto;color:#cbb9ad">{p}</p><div class="btns">{bk_btn('', cls='btn btn--gold', txt='Reservar ahora')}<a class="btn btn--ghost-l" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener">{IC['wa']}Escribir por WhatsApp</a></div></div></section>'''

# ------------------------------------------------------------------ carta (filas)
CAT_IC = {'alisados': 'drop', 'color': 'palette', 'cortes': 'scis', 'unas': 'polish', 'cejas': 'eye', 'facial': 'leaf', 'masajes': 'lotus'}

def _tags(*ts):
    return '<ul class="sv-tags">' + ''.join(f'<li class="{c}">{IC[i]}{t}</li>' for c, i, t in ts) + '</ul>'

def row(it, cat):
    icon = f'<div class="sv-ic" aria-hidden="true">{IC[CAT_IC.get(cat, "spark")]}</div>'
    if it.get('wa'):
        tags = _tags(('t-wa', 'wa', 'Te respondemos por WhatsApp'), ('', 'heart', 'Precio según tu caso'))
        return f'''<div class="row rv" data-k="{E(it.get('k', ''))}">{icon}<div class="sv-main"><div class="nm">{E(it['n'])}<small>Consultar</small></div><div class="ds">{E(it['d'])}</div>{tags}</div><div class="meta"><div class="pr" style="font-size:1rem">Precio a medida</div><div class="du">te respondemos por WhatsApp</div></div><div class="act"><a class="btn btn--sm btn--ghost" href="{wa_link('Hola NM Francy’s, quería información y cita para: ' + it['n'])}" target="_blank" rel="noopener">Consultar</a></div></div>'''
    vs = variantes(it)
    s = B[it['b']]
    pop = '<small>Muy pedido</small>' if it.get('pop') else ''
    if len(vs) == 1:
        v = vs[0]
        antes = f'<s>{it["antes"]} €</s>' if it.get('antes') else ''
        info = f'{v["p"]} € · {v["d"]} · agenda abierta en este servicio'
        tags = _tags(('', 'clock', f'Duración: {v["d"]}'), ('t-ok', 'bolt', 'Reserva online al momento'), *([('t-promo', 'gift', 'Precio de promoción')] if it.get('antes') else []))
        return f'''<div class="row rv" data-k="{E(it.get('k', ''))}">{icon}<div class="sv-main"><div class="nm">{E(it['n'])}{pop}</div><div class="ds">{E(it['d'])}</div>{tags}</div><div class="meta"><div class="pr">{antes}{v['p']} €</div><div class="du">{v['d']}</div></div><div class="act">{bk_btn(it['n'], v['id'], info)}</div></div>'''
    opts = ''.join(f'<button class="opt" type="button" data-bk data-serv="{E(it["n"] + " · " + v["l"])}" data-var="{v["id"]}" data-info="{E(v["p"] + " € · " + v["d"] + " · agenda abierta en este servicio")}">{E(v["l"])}<b>{v["p"]} € · <span style="font-family:var(--sans);font-size:.75rem;color:var(--muted)">{v["d"]}</span></b></button>' for v in vs)
    mn = min(int(v['p']) for v in vs)
    tags = _tags(('', 'spark', f'{len(vs)} opciones: elige la tuya y reserva'), ('t-ok', 'bolt', 'Reserva online al momento'))
    return f'''<div class="row rv row--opts" data-k="{E(it.get('k', ''))}">{icon}<div class="sv-main"><div class="nm">{E(it['n'])}{pop}</div><div class="ds">{E(it['d'])}</div>{tags}<div class="opts">{opts}</div></div><div class="meta"><div class="pr"><span style="font-family:var(--sans);font-size:.75rem;color:var(--muted)">desde</span> {mn} €</div><div class="du">{len(vs)} opciones</div></div><div class="act"></div></div>'''

def carta_html(keys=None, finder=True, titulo=True):
    keys = keys or [c[0] for c in CARTA]
    total = sum(len(CAT[k][3]) for k in keys)
    chips = ''
    if finder and len(keys) > 1:
        chips = '<div class="chips"><button class="chip on" data-f="all">Todo</button>' + ''.join(f'<button class="chip" data-f="{k}">{CAT[k][1].split(" ·")[0]}<i>{len(CAT[k][3])}</i></button>' for k in keys) + '</div>'
    top = ''
    if finder:
        top = f'''<div class="finder-top"><label class="search">{IC['search']}<span class="sr">Buscar servicio</span><input type="search" placeholder="Busca: alisado, mechas, lifting, pedicura…" autocomplete="off"></label><span class="f-count" data-n>{total} servicios</span></div>{chips}'''
    cats = ''
    for k in keys:
        c = CAT[k]
        h = f'<div class="cat-h"><h3>{c[1]}</h3><a href="{c[2]}">Ver especialidad →</a></div>' if titulo else ''
        cats += f'<div class="cat" data-cat="{k}">{h}' + ''.join(row(i, k) for i in c[3]) + '</div>'
    return f'''<div class="finder" data-finder>{top}<div class="carta">{cats}</div><div class="empty" hidden>No encontramos ese servicio. <a class="link" href="{wa_link('Hola NM Francy’s, ¿hacéis este servicio?: ')}" target="_blank" rel="noopener">Pregúntanos por WhatsApp</a></div>
<p class="note">{IC['shield']}<span>Precios y duraciones de la agenda oficial del salón en Booksy. Al pulsar <b>Reservar</b> se abre la agenda real directamente en ese servicio, sin salir de la web. Los servicios marcados como «Consultar» se reservan por WhatsApp.</span></p></div>'''

# ------------------------------------------------------------------ reseñas
def review(r, dark=False):
    sv = f'<span class="sv">{E(r["serv"])}</span>' if r.get('serv') else ''
    return f'''<article class="review" data-tag="{r['tag']}" data-src="{r['src']}"><div class="st" aria-label="5 de 5 estrellas">★★★★★</div><p>“{E(r['t'])}”</p>{sv}<div class="who"><span class="av">{E(r['n'][0])}</span><span><b>{E(r['n'])}</b>{E(r['cuando'])}</span><span class="src">{r['src']}</span></div></article>'''

def reviews_carousel(tags=None, dark=True, titulo='Lo que dicen <em>nuestras clientas</em>'):
    lst = [r for r in RES['lista'] if not tags or r['tag'] in tags]
    if len(lst) < 3: lst = RES['lista'][:8]
    return f'''<section class="sec {'bg-ink' if dark else 'bg-nude'}"><div class="wrap rv-wrap"><div class="sec-head"><div><span class="eyebrow">Opiniones reales</span><h2>{titulo}</h2><p class="lead">4,8 ★ en Google con 61 reseñas y 5,0 ★ en Booksy con 31. Textos reales, sin retoques.</p></div><div class="rv-nav"><button data-dir="-1" aria-label="Anteriores">{IC['left']}</button><button data-dir="1" aria-label="Siguientes">{IC['right']}</button></div></div>
<div class="rv-track">{''.join(review(r) for r in lst)}</div><p style="margin-top:18px"><a class="link" href="opiniones.html" style="{'color:#fff' if dark else ''}">Leer todas las opiniones</a></p></div></section>'''

# ------------------------------------------------------------------ FAQ
def faq_html(items):
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in items]}
    body = ''.join(f'<details><summary>{E(q)}</summary><p>{a}</p></details>' for q, a in items)
    return f'<div class="faq">{body}</div><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'

FAQ_GEN = [
 ('¿Cómo reservo mi cita?', 'Pulsa <b>Reservar</b> en cualquier servicio: se abre la agenda oficial del salón dentro de la web, eliges día, hora y profesional y recibes la confirmación al momento. También puedes llamarnos al 660 854 871 o escribirnos por WhatsApp.'),
 ('¿Atendéis sin cita?', 'Trabajamos con cita previa para dedicarte el tiempo que mereces. Si te pilla cerca, escríbenos por WhatsApp: si hay un hueco libre, te lo decimos.'),
 ('¿Dónde estáis exactamente?', 'En la calle San Luis, 44 (bajo), en el barrio de Los Mallos de A Coruña, cerca de la Cafetería Ander.'),
 ('¿Qué formas de pago aceptáis?', 'Efectivo y tarjeta. En Booksy además puedes regalar tarjetas regalo y comprar bonos de sesiones.'),
 ('¿Habláis portugués?', 'Sí. Somos un equipo brasileño: <i>falamos português</i> y castellano.'),
]

# ------------------------------------------------------------------ páginas
PAGES = {}

BR_FLAG = ('<svg class="flag-br" viewBox="0 0 28 20" width="20" height="14" aria-label="Brasil" role="img" style="display:inline-block;vertical-align:-2px;border-radius:2px">'
           '<rect width="28" height="20" fill="#229E45"/><path d="M14 2.5 25.5 10 14 17.5 2.5 10z" fill="#F8E509"/><circle cx="14" cy="10" r="4.6" fill="#2B49A3"/>'
           '<path d="M9.6 9.2c3-.6 6.2-.1 8.8 1.4" stroke="#fff" stroke-width=".9" fill="none"/></svg>')

def write(name, content):
    content = decorar(name, content.replace('🇧🇷', BR_FLAG))
    content = re.sub(r'''(assets/(?:css|js)/[\w.-]+\.(?:css|js))(["'])''', lambda m: m.group(1) + '?v=' + ASSET_V + m.group(2), content)  # evita que el navegador use CSS/JS viejos
    PAGES[name] = content
    open(name, 'w', encoding='utf-8').write(content)

def spec_cards(excluir=None):
    out = ''
    for i, (k, t, s, p, img) in enumerate(ESPEC):
        if k == excluir: continue
        m = min_cat(k)
        fr = f'<span class="from">desde {m} €</span>' if m else '<span class="from">consultar</span>'
        out += f'<a class="spec rv d{i % 3}" href="{p}"><img src="assets/img/{img}.webp" alt="{t} en NM Francy’s" loading="lazy"><span class="n">0{i + 1}</span>{fr}<h3>{t}</h3><p>{s}</p><span class="go">Descubrir</span></a>'
    return out

def calc_html():
    def vv(nombre, img):
        it = {'b': nombre}
        return {'n': nombre.replace('Alisado Brasileño', 'Alisado brasileño'), 'img': f'assets/img/{img}.webp', 'v': variantes(it)}
    data = [vv('Alisado Brasileño', 'cobrizo-liso'), vv('Alisado orgánico', 'mechas-castano')]
    return f'''<div class="calc rv" data-calc><script type="application/json">{json.dumps(data, ensure_ascii=False)}</script>
<div class="calc-img"><img src="assets/img/cobrizo-liso.webp" alt="Resultado de alisado en NM Francy’s" loading="lazy"></div>
<div class="calc-body"><span class="eyebrow">Calcula tu alisado</span><h3 style="font-size:2.1rem">Elige técnica y largo, <em>y reserva</em></h3>
<p class="muted" style="font-size:.95rem">Precio y duración reales de la agenda. El botón abre la reserva exactamente en tu opción.</p>
<div class="seg" data-tipo><button class="on" type="button">Brasileño</button><button type="button">Orgánico</button></div><br>
<div class="seg" data-largo><button type="button">Pelo corto</button><button class="on" type="button">Pelo medio</button><button type="button">Pelo largo</button></div>
<div class="hair-meter" aria-hidden="true">{'<i></i>' * 9}</div>
<div class="calc-out"><div class="big" data-c-price>70<sup>€</sup></div><div class="sm"><b data-c-name style="color:var(--ink)">Alisado brasileño · Pelo medio</b><br>Duración: <span data-c-dur>3 h</span><br>Incluye lavado, aplicación y sellado</div></div>
<div class="btns"><a class="btn btn--gold" href="{N['booksy']}" data-bk data-c-btn data-serv="" data-var="" data-info="">{IC['cal']}Reservar esta opción</a><a class="link" href="alisados.html">Todo sobre alisados</a></div></div></div>'''

STEPS_ALISADO = [('Diagnóstico', 'Valoramos tu pelo, su historial químico y el resultado que buscas.'),
                 ('Lavado preparatorio', 'Limpieza profunda para abrir la cutícula y que el tratamiento penetre.'),
                 ('Aplicación', 'Mechón a mechón, con la cantidad justa según tu tipo de cabello.'),
                 ('Sellado', 'Secado y plancha, protegiendo tus orejas con orejeras térmicas.'),
                 ('Brillo y consejos', 'Te explicamos los cuidados para que el liso dure mucho más.')]

def steps(lst):
    ring = '<svg class="st-ring" viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="37"/></svg>'
    items = ''.join(f'<div class="step" style="--i:{i}" tabindex="0"><div class="dot">{ring}<span>{i + 1}</span></div><h4>{E(t)}</h4><p>{E(p)}</p><span class="st-bar" aria-hidden="true"><i></i></span></div>' for i, (t, p) in enumerate(lst))
    return f'<div class="steps" data-steps style="--n:{len(lst)}"><div class="st-track" aria-hidden="true"><i class="st-fill"></i></div>{items}</div>'

TEAM = [
 ('Francys', 'Fundadora · peluquera', 'w:rubio-largo', 'F', 'Ana Francisca dos Santos, «Francys», trajo de Brasil la técnica y el mimo de los alisados, el color y los cortes. Es el alma de la casa.', 'Encantada con Francys, siempre acierta en el corte y peinado que le pido.', ['Alisados', 'Color', 'Cortes'], '🇧🇷'),
 ('Nina', 'Peluquería y color', 'w:mechas-castano', 'N', 'Detallista y dedicada: mechas, rubios y cortes que nuestras clientas nombran una y otra vez en sus reseñas.', 'Nina muy detallista y dedicada. Volveré sin dudarlo.', ['Mechas', 'Rubios', 'Cortes'], '✂️'),
 ('María', 'Masajista', 'w:cabina-masaje', 'M', 'Masajes descontracturantes, relajantes y de piernas con técnica brasileña. Y siempre con un té o un café.', 'María tiene unas manos que valen oro.', ['Masajes', 'Bienestar'], '🇧🇷'),
 ('Thaís Teixeira', 'Cejas, pestañas, uñas y facial', 'thais-retrato', 'T', 'Especialista en diseño de cejas (Beauty Dream Brows Studio): laminado, lifting, extensiones de pestañas, Soft Gel y limpiezas faciales.', 'Thaís es la profesional que yo necesitaba.', ['Cejas', 'Pestañas', 'Uñas', 'Facial'], '5,0 ★'),
]

def team_html():
    out = ''
    for i, (n, role, img, ini, bio, q, tags, flag) in enumerate(TEAM):
        work = img.startswith('w:')
        ph = f'<img src="assets/img/{img[2:]}.webp" alt="Trabajo de {n}" loading="lazy"><span class="ini">{ini}</span>' if work else f'<img src="assets/img/{img}.webp" alt="{n}" loading="lazy">'
        ig = '' if work else f' <a class="link" style="font-size:.7rem" href="{N["ig_thais"]}" target="_blank" rel="noopener">@bdbrowsthais</a>'
        out += f'<article class="member rv d{i % 3}"><div class="ph{" work" if work else ""}">{ph}<span class="flag">{flag}</span></div><div class="bd"><h3>{n}</h3><div class="role">{role}</div><blockquote>“{q}”</blockquote><p>{bio}{ig}</p><div class="tags">{"".join(f"<span>{t}</span>" for t in tags)}</div></div></article>'
    return f'<div class="team">{out}</div>'

AMEN = [('coffee', 'Café, té y chocolatitos', 'Te recibimos como en casa, con algo calentito mientras esperas.'),
        ('shield', 'Higiene estricta', 'Productos profesionales y material desinfectado entre clienta y clienta.'),
        ('heart', 'Detalles que cuidan', 'Orejeras térmicas al planchar, asesoramiento sincero y trato cercano.'),
        ('globe', 'Acento brasileño', 'Equipo brasileño afincado en A Coruña: técnica de Brasil y trato cercano.'),
        ('card', 'Tarjeta o efectivo', 'Paga como prefieras. Tarjetas regalo y bonos en Booksy.'),
        ('cal', 'Reserva 24 h', 'La agenda está abierta online a cualquier hora, también en domingo.'),
        ('scis', 'Unisex', 'Cortes de mujer, caballero e infantil en el mismo salón.'),
        ('gift', 'Regala belleza', 'Tarjetas regalo y bonos de varias sesiones para usar cuando quieras.')]

def amen_html(n=8):
    return '<div class="amen">' + ''.join(f'<div class="rv">{IC[i]}<span><b>{t}</b>{p}</span></div>' for i, t, p in AMEN[:n]) + '</div>'

def bento():
    fotos = [('recepcion', 'Recepción', 'b1'), ('salon-lavacabezas', 'Zona de peluquería', 'b2'), ('cabina-masaje', 'Cabina de masajes', 'b3'),
             ('puesto-manicura', 'Puesto de manicura', 'b4'), ('fachada', 'Nuestra fachada en San Luis, 44', 'b5')]
    return '<div class="bento" data-lb-group>' + ''.join(f'<figure class="{c} rv"><a href="assets/img/{f}.webp" data-lb><img src="assets/img/{f}.webp" alt="{t}" loading="lazy"></a><figcaption>{t}</figcaption></figure>' for f, t, c in fotos) + '</div>'

HL = [('Uñas', 'unas-nude', '17939022857844428'), ('Rubios', 'rubio-ondas', '18047044546623938'), ('Corte mujer', 'corte-morena-ondas', '18022405898297426'),
      ('Masaje', 'cabina-masaje', '18002827469711002'), ('Cejas', 'cejas-4', '18290387491089097'), ('Especialización', 'cobrizo-liso', '18040864165754016'), ('Nuestro Espazo', 'recepcion', '18225686968260526')]

def instagram_html():
    hl = ''.join(f'<a href="https://www.instagram.com/stories/highlights/{h}/" target="_blank" rel="noopener"><i><img src="assets/img/{img}.webp" alt="" loading="lazy"></i>{t}</a>' for t, img, h in HL)
    grid_imgs = ['rubio-largo', 'unas-rosa', 'cejas-laminado-2', 'cobrizo-liso', 'unas-rojas', 'lifting-1', 'rubio-platino', 'unas-color', 'mechas-castano', 'cejas-7', 'rubio-ondas', 'unas-nude']
    grid = ''.join(f'<a href="{N["ig"]}" target="_blank" rel="noopener" aria-label="Ver en Instagram"><img src="assets/img/{g}.webp" alt="" loading="lazy"></a>' for g in grid_imgs)
    return f'''<section class="sec"><div class="wrap"><div class="ig-head rv"><span class="ig-av"><span><img src="assets/img/mono-negro.png" alt=""></span></span><div><span class="eyebrow" style="margin-bottom:.4rem">Síguenos</span><h2 style="margin:0">@{N['ig_user']}</h2><p class="muted" style="margin:.2rem 0 0">Cabelo, make, nails · Estética, sobrancelha · Depilação</p></div><div class="ig-stats" style="margin-left:auto"><span><b data-count="68">68</b>publicaciones</span><span><b data-count="300">300</b>seguidores</span><span><b>7</b>destacados</span></div></div>
<div class="hl">{hl}</div><div class="ig-grid">{grid}</div><p class="center" style="margin-top:26px"><a class="btn btn--ghost" href="{N['ig']}" target="_blank" rel="noopener">{IC['ig']}Ver más en Instagram</a></p></div></section>'''

def visit_html():
    h = ''.join(f'<tr data-d="{d}"><td>{n}</td><td>{t}</td></tr>' for n, d, t in HORARIO)
    q = urllib.parse.quote('Peluquería NM Francy’s, Calle San Luis 44, 15007 A Coruña')
    return f'''<div class="visit rv"><div class="vb"><span class="eyebrow">Ven a vernos</span><h2>En pleno <em>Los Mallos</em></h2>
<div class="info"><div>{IC['pin']}<span><b>Dirección</b>{N['dir']}, {N['cp']}<br><span class="muted">{N['ref']}</span></span></div>
<div>{IC['tel']}<span><b>Teléfono y WhatsApp</b><a href="tel:{N['tel_e164']}">{N['tel']}</a> · <a href="tel:{N['tel2_e164']}">{N['tel2']}</a></span></div>
<div>{IC['mail']}<span><b>Email</b><a href="mailto:{N['mail']}">{N['mail']}</a></span></div>
<div>{IC['clock']}<span style="flex:1"><b>Horario · con cita previa</b><table class="hours">{h}</table><small class="muted">Cejas, pestañas y uñas con Thaís: martes a viernes 10:00–19:00 y sábado 11:00–18:00 (según su agenda).</small></span></div></div>
<div class="btns"><a class="btn" href="{N['maps']}" target="_blank" rel="noopener">{IC['pin']}Cómo llegar</a><a class="btn btn--wa" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener">{IC['wa']}WhatsApp</a></div></div>
<iframe title="Mapa: NM Francy’s en Calle San Luis 44, A Coruña" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={q}&z=16&output=embed"></iframe></div>'''


# ---------- CABECERA DEL INICIO: 3 (por defecto), 2 (arcos, header-2.html) y 7 (vídeo, header-7.html) ----------
def _rot(color=''):
    return '<b class="rot-wrap"><span class="rot" data-rot="alisados brasileños|rubios y mechas|uñas perfectas|cejas y pestañas|masajes que relajan"><span>alisados brasileños</span></span></b>'

def _badges():
    return ('<div class="hx-badges"><div class="badge"><span class="ic">G</span><span><b data-count="4.8">4,8</b> <span class="stars">★★★★★</span><br>61 reseñas en Google</span></div>'
            '<div class="badge"><span class="ic">B</span><span><b data-count="5.0">5,0</b> <span class="stars">★★★★★</span><br>31 reseñas en Booksy</span></div>'
            '<div class="badge"><span class="ic">🇧🇷</span><span><b style="font-size:1.1rem">Técnica<br>brasileña</b></span></div></div>')

def hero_opcion(n):
    pill = '<span class="hero-pill"><i></i>De Brasil 🇧🇷 a Los Mallos · A Coruña</span>'
    h1 = 'Tu belleza,<br><em class="shine">nuestro arte.</em>'
    lead = f'Especialistas en {_rot()} con técnica y cariño de Brasil, en la calle San Luis, 44.'
    if n == 2:   # centrado con arcos de fotos que llevan a cada especialidad
        arcos = [('rubio-largo', 'Alisados', 'alisados.html'), ('mechas-castano', 'Color y mechas', 'color.html'), ('unas-rosa', 'Uñas', 'unas.html'),
                 ('lifting-2', 'Cejas y pestañas', 'cejas-y-pestanas.html'), ('cabina-masaje', 'Masajes', 'masajes.html')]
        ar = ''.join('<a class="arch" href="%s"><img src="assets/img/h/%s.webp" alt="" loading="%s" decoding="async"><span>%s</span></a>' % (u, f, 'eager' if i < 3 else 'lazy', t) for i, (f, t, u) in enumerate(arcos))
        return f"""<section class="hx hx2"><img class="hx2-mono" src="assets/img/mono-oro.png" alt="" aria-hidden="true">
<div class="wrap hx2-top"><span class="eyebrow c">Peluquería unisex y estética · A Coruña</span><h1>{h1}</h1><p class="lead">{lead}</p>
<div class="btns">{bk_btn('', cls='btn btn--gold btn--lg', txt='Reservar cita online')}<a class="btn btn--ghost btn--lg" href="servicios.html">Ver precios</a></div></div>
<div class="wrap"><div class="hx2-arches">{ar}</div>{_badges()}</div></section>"""
    if n == 7:   # vídeo de fondo (hecho con las fotos reales del salón → tools/hacer_video.py)
        return f"""<section class="hx hx1 hx7"><div class="hx7-vid" aria-hidden="true"><video autoplay muted loop playsinline preload="auto"><source src="assets/video/hero-movil.mp4" type="video/mp4" media="(max-width:700px)"><source src="assets/video/hero.mp4" type="video/mp4"></video></div><div class="hx1-shade" aria-hidden="true"></div>
<div class="wrap hx1-in"><img class="hx1-logo" src="assets/img/logo-crema.png" alt="NM Francy’s · Peluquería unisex">
{pill}<h1>{h1}</h1><p class="lead">{lead}</p>
<div class="btns">{bk_btn('', cls='btn btn--gold btn--lg', txt='Reservar cita online')}<a class="btn btn--ghost-l btn--lg" href="servicios.html">Ver precios</a></div></div>
<div class="hx1-bar"><span><b>4,8 ★</b> Google · 61 reseñas</span><span><b>5,0 ★</b> Booksy · 31 reseñas</span><span>Técnica brasileña</span><span>Calle San Luis, 44</span></div>
<script>(function(){{var v=document.querySelector('.hx7 video');if(!v)return;if(matchMedia('(prefers-reduced-motion:reduce)').matches){{v.removeAttribute('autoplay');v.pause();return}}var go=function(){{var p=v.play();if(p&&p.catch)p.catch(function(){{}})}};go();v.addEventListener('canplay',go);document.addEventListener('visibilitychange',function(){{if(!document.hidden)go()}})}})()</script></section>"""
    # n == 3 (por defecto): mitad oscura con texto + columnas de fotos que suben y bajan
    c1 = ['rubio-platino', 'unas-nude', 'cobrizo-liso', 'lifting-2']
    c2 = ['unas-rojas', 'rubio-ondas', 'combo-mirada', 'corte-morena-ondas']
    c3 = ['mechas-castano', 'unas-rosa', 'rubio-largo', 'cejas-laminado-2']
    col = lambda lst, cls: f'<div class="hx3-col {cls}"><div class="hx3-trk">' + ''.join(f'<img src="assets/img/h/{f}.webp" alt="" loading="lazy" decoding="async">' for f in lst * 2) + '</div></div>'
    return f'''<section class="hx hx3"><div class="hx3-l"><div class="hx3-txt">
<span class="eyebrow">De Brasil 🇧🇷 a Los Mallos</span><h1>{h1}</h1><p class="lead">{lead}</p>
<div class="btns">{bk_btn('', cls='btn btn--gold btn--lg', txt='Reservar cita online')}<a class="btn btn--ghost-l btn--lg" href="servicios.html">Ver precios</a></div>
<div class="hx3-stats"><div><b>4,8 ★</b><span>Google · 61</span></div><div><b>5,0 ★</b><span>Booksy · 31</span></div><div><b>{n_servicios()}</b><span>servicios reservables</span></div></div></div></div>
<div class="hx3-r" aria-hidden="true">{col(c1, 'up')}{col(c2, 'down')}{col(c3, 'up s')}<div class="hx3-seal"><svg viewBox="0 0 120 120"><defs><path id="cp3" d="M60,60 m-46,0 a46,46 0 1,1 92,0 a46,46 0 1,1 -92,0"/></defs><text><textPath href="#cp3">Peluquería unisex · NM Francy’s · A Coruña ·</textPath></text></svg><img src="assets/img/mono-negro.png" alt=""></div></div></section>'''


def barra_opciones(n):
    it = ''.join(f'<a href="{h}"{" class=on" if k == n else ""}>{t}</a>' for k, h, t in [(3, 'index.html', '<i>Portada </i>3'), (2, 'header-2.html', '<i>Portada </i>2'), (7, 'header-7.html', '<i>Portada </i>7<i> · vídeo</i>')])
    return f'<nav class="opt-bar" aria-label="Opciones de portada"><span>Portada</span>{it}</nav>' + (
        '<script>(function(){var b=document.querySelector(".opt-bar");if(!b)return;var t=false;function f(){t=false;b.classList.toggle("show",window.scrollY>380)}'
        'window.addEventListener("scroll",function(){if(!t){t=true;requestAnimationFrame(f)}},{passive:true});f()})()</script>')

# ---------- INICIO
def index():
    pops = [(c, i) for c in CARTA for i in c[3] if i.get('pop') and not i.get('wa')][:6]
    def popcard(c, it):
        vs = variantes(it); mn = min(int(v['p']) for v in vs)
        icon = {'alisados': 'spark', 'color': 'leaf', 'cortes': 'scis', 'unas': 'heart', 'cejas': 'spark', 'facial': 'leaf'}.get(c[0], 'spark')
        v = vs[0] if len(vs) == 1 else None
        btn = bk_btn(it['n'], v['id'], f'{v["p"]} € · {v["d"]} · agenda abierta en este servicio') if v else f'<a class="btn btn--sm btn--ghost" href="{c[2]}#carta">Elegir opción</a>'
        return f'<article class="card rv"><span class="ic">{IC[icon]}</span><h3>{E(it["n"])}</h3><p>{E(it["d"])}</p><div class="ft"><span><small>{"desde " if len(vs) > 1 else ""}precio</small><b>{mn} €</b></span>{btn}</div></article>'
    cards = ''.join(popcard(c, i) for c, i in pops)
    combo = B['Mirada Perfecta']['variants'][0]
    body = f'''
<section class="hero"><div class="ph-bg" aria-hidden="true"><div class="blobs"><i></i><i></i><i></i></div><span class="bigword">Francy’s</span>{wm('a-balayage', 'wm-h1', .25)}{wm('a-ipe', 'wm-h2', .12)}{wm('a-monstera', 'wm-h3', .18)}{butterflies(4)}{sparkles(10)}</div><div class="wrap">
<div class="hero-txt"><span class="hero-pill rv in"><i></i>De Brasil 🇧🇷 a Los Mallos · A Coruña</span>
<h1 class="rv in">Tu belleza,<br><em class="shine">nuestro arte.</em></h1>
<p class="lead rv in d1">Especialistas en <b class="rot-wrap"><span class="rot" data-rot="alisados brasileños|rubios y mechas|uñas perfectas|cejas y pestañas|masajes que relajan"><span>alisados brasileños</span></span></b> con técnica y cariño de Brasil, en la calle San Luis, 44.</p>
<div class="btns rv in d2">{bk_btn('', cls='btn btn--gold btn--lg', txt='Reservar cita online')}<a class="btn btn--ghost" href="servicios.html">Ver precios</a></div>
<div class="hero-badges rv in d3"><div class="badge"><span class="ic">G</span><span><b data-count="4.8">4,8</b> <span class="stars">★★★★★</span><br>61 reseñas en Google</span></div><div class="badge"><span class="ic">B</span><span><b data-count="5.0">5,0</b> <span class="stars">★★★★★</span><br>31 reseñas en Booksy</span></div><div class="badge"><span class="ic">🇧🇷</span><span><b style="font-size:1.1rem">Técnica<br>brasileña</b></span></div></div></div>
<div class="hero-art" data-tilt aria-hidden="true"><span class="ph-ring"></span>
<figure class="f1"><img src="assets/img/rubio-largo.webp" alt="" fetchpriority="high"></figure>
<figure class="f2"><img src="assets/img/unas-rosa.webp" alt=""></figure>
<figure class="f3"><img src="assets/img/cejas-laminado-1.webp" alt=""></figure>
<figure class="f4"><img src="assets/img/fachada.webp" alt=""></figure>
<div class="mono"><svg viewBox="0 0 120 120"><defs><path id="cp" d="M60,60 m-46,0 a46,46 0 1,1 92,0 a46,46 0 1,1 -92,0"/></defs><text><textPath href="#cp">Peluquería unisex · NM Francy’s · A Coruña ·</textPath></text></svg><img src="assets/img/mono-negro.png" alt=""></div>
<span class="chip-float c1">✨ Alisado desde <b>60 €</b></span><span class="chip-float c2">💅 Manicura desde <b>10 €</b></span><span class="chip-float c3">🦋 Cejas desde <b>{min_cat('cejas')} €</b></span>
</div></div>{wave()}</section>
<div class="marquee" aria-hidden="true"><div class="track">{''.join(f'<span>{x}</span>' for x in ['Alisado brasileño', 'Alisado orgánico', 'Rubios', 'Morenas iluminadas', 'Laminado de cejas', 'Lifting de pestañas', 'Soft Gel', 'Pedicura spa', 'Limpieza facial', 'Masajes'] * 2)}</div></div>
<div class="marquee m2" aria-hidden="true"><div class="track">{''.join(f'<span>{x}</span>' for x in ['Tu belleza, nuestro arte', 'Peluquería unisex', 'Uñas · cejas · pestañas', 'Café y chocolatitos', 'Calle San Luis, 44'] * 3)}</div></div>

<section class="sec"><img class="watermark" src="assets/img/mono-negro.png" alt=""><div class="wrap split">
<div class="photo-stack rv"><img class="p1" src="assets/img/recepcion.webp" alt="Recepción de NM Francy’s" loading="lazy"><img class="p2" src="assets/img/mechas-castano.webp" alt="Mechas realizadas en el salón" loading="lazy"><div class="tag"><b>San Luis, 44</b>Los Mallos · A Coruña</div></div>
<div><span class="eyebrow">Sobre nosotras</span><p class="manifesto rv">De Brasil a A Coruña, con un objetivo: que salgas <em>sintiéndote especial</em>.</p>
<p class="rv">En <b>NM Francy’s</b> cuidamos tu cabello y tu belleza con técnicas brasileñas y atención totalmente personalizada. Somos especialistas en <b>alisado brasileño, queratina, alisado orgánico y tratamientos antiencrespamiento</b>, con productos de calidad que respetan la salud del pelo.</p>
<p class="rv">Y además, todo lo demás bajo el mismo techo: color y mechas, cortes unisex, uñas, cejas y pestañas, limpiezas faciales, depilación y masajes. Un espacio acogedor donde te recibimos con un café y te tratamos como en casa.</p>
<div class="sig rv"><img src="assets/img/mono-oro.png" alt=""><span><b>Francys</b><small>Ana Francisca dos Santos · fundadora</small></span></div></div></div>
<div class="wrap"><div class="stats rv"><div><b data-count="4.8">4,8</b><span>en Google</span></div><div><b data-count="92">92</b><span>reseñas</span></div><div><b data-count="{n_servicios()}">{n_servicios()}</b><span>opciones online</span></div><div><b>7</b><span>especialidades</span></div></div></div></section>

<section class="sec bg-nude"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Especialidades</span><h2>Todo lo que te hacemos, <em>con mimo</em></h2><p class="lead">Elige una especialidad para ver precios, fotos de trabajos reales y reservar el servicio exacto.</p></div><a class="link" href="servicios.html">Carta completa</a></div>
<div class="spec-grid">{spec_cards()}<a class="spec rv" href="servicios.html" style="background:var(--ink)"><span class="n">→</span><h3>Carta completa</h3><p>{n_servicios()} opciones con precio y duración, todas reservables al instante.</p><span class="go">Ver precios</span></a></div></div></section>

<section class="sec"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Reserva en 10 segundos</span><h2>Los favoritos <em>de nuestras clientas</em></h2><p class="lead">Pulsa reservar y la agenda real se abre directamente en ese servicio, sin salir de aquí.</p></div>
<form action="servicios.html" class="search" style="flex:0 1 420px" role="search">{IC['search']}<label class="sr" for="q-home">Buscar servicio</label><input id="q-home" name="q" type="search" placeholder="¿Qué te hacemos hoy?"></form></div>
<div class="cards">{cards}</div></div></section>

<section class="sec bg-ink"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Nuestra especialidad</span><h2>El alisado que <em>te devuelve el tiempo</em></h2><p class="lead">Menos encrespamiento, más brillo y menos tiempo delante del espejo cada mañana. Calcula el tuyo y reserva.</p></div></div>
{calc_html()}<div style="margin-top:70px">{steps(STEPS_ALISADO)}</div></div></section>

<section class="sec"><div class="wrap"><div class="promo rv"><div class="pi"><img src="assets/img/combo-mirada.webp" alt="Combo Mirada Perfecta: laminado de cejas y lifting de pestañas" loading="lazy"></div>
<div class="pb"><span class="eyebrow">Combo destacado</span><h2>Mirada <em>Perfecta</em></h2><p>Laminado de cejas + lifting de pestañas en una sola cita, con Thaís.</p><div class="price-tag"><b>{precio(combo['price'])} €</b><s>75 €</s><span>Ahorras 25 €</span></div>
<ul class="ticks"><li>Cejas alineadas, más voluminosas y definidas</li><li>Pestañas elevadas con tratamiento y tinte</li><li>{dur(combo['dur'])} · resultado que dura semanas</li></ul>
<div class="btns">{bk_btn('Combo Mirada Perfecta', combo['id'], f"{precio(combo['price'])} € · {dur(combo['dur'])} · agenda abierta en este servicio", cls='btn btn--gold', txt='Reservar el combo')}<a class="btn btn--ghost-l" href="cejas-y-pestanas.html">Ver cejas y pestañas</a></div></div></div></div></section>

<section class="sec bg-nude" id="equipo"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">El equipo</span><h2>Manos expertas <em>con acento brasileño</em></h2><p class="lead">Cuatro profesionales, cada una en lo suyo. Así puedes hacerte el pelo, las uñas y las cejas en la misma visita.</p></div><a class="link" href="el-salon.html">Conócenos</a></div>{team_html()}</div></section>

<section class="sec"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Nuestro espacio</span><h2>Un rincón acogedor <em>en San Luis</em></h2><p class="lead">Peluquería, puesto de manicura y cabina privada para estética y masajes. Pulsa en las fotos para verlas en grande.</p></div><a class="link" href="galeria.html">Galería completa</a></div>{bento()}{amen_html()}</div></section>

{reviews_carousel()}

<section class="sec bg-nude"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Trabajos reales</span><h2>Hecho <em>en NM Francy’s</em></h2></div><a class="link" href="galeria.html">Ver galería</a></div>
<div class="strip" data-lb-group>{''.join(f'<a href="assets/img/{g}.webp" data-lb><img src="assets/img/{g}.webp" alt="{a}" loading="lazy"></a>' for g, a in [('rubio-platino', 'Rubio platino'), ('unas-nude', 'Manicura nude con brillo'), ('lifting-2', 'Lifting de pestañas'), ('cobrizo-liso', 'Cobrizo con alisado'), ('unas-rojas', 'Manicura roja'), ('cejas-laminado-2', 'Laminado de cejas'), ('rubio-ondas', 'Rubio con ondas'), ('unas-color', 'Uñas de colores'), ('mechas-castano', 'Mechas en castaño')])}</div></div></section>

{instagram_html()}

<section class="sec bg-nude"><div class="wrap"><div class="center" style="margin-bottom:40px"><span class="eyebrow c">Preguntas frecuentes</span><h2>¿Tienes <em>dudas</em>?</h2></div>{faq_html(FAQ_GEN + [('¿Cuánto dura un alisado brasileño?', 'Depende del tipo de cabello y de los cuidados en casa; nuestras clientas cuentan en sus reseñas que les sigue durando meses después. Te explicamos los cuidados para alargarlo.')])}</div></section>

<section class="sec"><div class="wrap">{visit_html()}</div></section>
{cta()}'''
    m = re.search(r'<section class="hero">.*?</section>\n(?=<div class="marquee")', body, re.S)
    css = '<link rel="stylesheet" href="assets/css/nm-hero.css"></head>'
    b3 = body[:m.start()] + hero_opcion(3) + '\n' + body[m.end():]
    write('index.html', (head('NM Francy’s · Peluquería unisex y estética en A Coruña | Alisados, uñas, cejas', 'Peluquería NM Francy’s en Calle San Luis 44, A Coruña: alisado brasileño y orgánico, mechas, cortes, uñas, cejas, pestañas, facial, depilación y masajes. 4,8★ en Google. Reserva online.', 'index.html') + header('index.html') + b3 + footer()).replace('</head>', css, 1).replace('</body>', barra_opciones(3) + '</body>', 1))
    # alternativas (no se indexan ni se traducen): 7 = vídeo de fondo, 2 = arcos de fotos
    for k, tt, dd in ((7, 'NM Francy’s · Portada con vídeo', 'Portada alternativa con vídeo de fondo.'), (2, 'NM Francy’s · Portada con arcos', 'Portada alternativa con arcos de fotos.')):
        bk = body[:m.start()] + hero_opcion(k) + '\n' + body[m.end():]
        pg = head(tt, dd, f'header-{k}.html') + header('index.html') + bk + footer()
        write(f'header-{k}.html', pg.replace('</head>', css, 1).replace('</body>', barra_opciones(k) + '</body>', 1))

# ---------- SERVICIOS (carta completa)
def servicios():
    body = page_hero('Servicios y precios', 'Nuestra carta, <em>clara y reservable</em>', f'{n_servicios()} opciones con precio y duración reales. Busca, filtra y reserva el servicio exacto: la agenda se abre dentro de la web.', 'unas-rosa', '<span>Servicios y precios</span>',
                     facts='<div><b>5–90 €</b>rango de precios</div><div><b>' + str(n_servicios()) + '</b>opciones online</div><div><b>24 h</b>reserva abierta</div>',
                     word='Carta', deco=('a-laurel', 'a-tijeras'), img2='rubio-platino', chip=f'📅 <b>{n_servicios()}</b> opciones reservables')
    body += f'<section class="sec--tight" style="padding-top:20px"><div class="wrap" id="carta">{carta_html()}</div></section>'
    body += f'<section class="sec bg-nude"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Por especialidad</span><h2>Descubre cada <em>especialidad</em></h2></div></div><div class="spec-grid">{spec_cards()}</div></div></section>'
    body += cta()
    write('servicios.html', head('Precios y servicios · NM Francy’s A Coruña', 'Carta completa de NM Francy’s con precios y duración: alisados, color, cortes, uñas, cejas, pestañas, facial, depilación y masajes. Reserva online cada servicio.', 'servicios.html') + header('servicios.html') + body + footer())

# ---------- ESPECIALIDADES
ESPEC_PAGES = {
 'alisados': dict(title='Alisado brasileño y orgánico en A Coruña · NM Francy’s', h1='Alisados <em>brasileños</em>', eyebrow='Especialidad de la casa',
   lead='Liso, brillo y adiós al encrespamiento con técnica brasileña. Alisado brasileño, alisado orgánico, queratina, botox capilar e hidratación con ozono.',
   img='cobrizo-liso', gal=['cobrizo-liso', 'rubio-largo', 'mechas-castano', 'rubio-platino'], tags=['alisado'],
   intro=('Expertas en alisados, queratina y tratamientos capilares', 'Nuestro equipo tiene amplia experiencia con <b>queratinas brasileñas, botox capilar y plástica capilar</b>, ideales para reparar, hidratar y devolver la vitalidad al cabello dañado. Reducen el encrespamiento, facilitan el peinado diario y te ahorran tiempo delante del espejo cada mañana.'),
   faq=[('¿Qué diferencia hay entre el alisado brasileño y el orgánico?', 'Los dos alisan y eliminan el encrespamiento. El orgánico utiliza una fórmula más suave con la fibra capilar. En el diagnóstico te recomendamos el más adecuado para tu pelo.'),
        ('¿Cómo sé qué largo elegir al reservar?', 'Corto: por encima de los hombros. Medio: hasta media espalda. Largo: por debajo. Si dudas, elige el que creas y lo ajustamos en el salón.'),
        ('¿Cuánto tiempo dura la cita?', 'Unas 3 horas (3 h 30 min en pelo largo con el brasileño). Te ofrecemos café o té mientras tanto.'),
        ('¿Puedo alisar un pelo con mechas o teñido?', 'Sí, con un buen diagnóstico previo. Muchas clientas combinan mechas y alisado; te diremos el orden y el tiempo entre servicios.')],
   steps=STEPS_ALISADO, calc=True),
 'color': dict(title='Mechas, rubios y color en A Coruña · NM Francy’s', h1='Color, mechas <em>y rubios</em>', eyebrow='Color',
   lead='Rubios luminosos, babylights, morenas iluminadas, cobrizos y tintes de raíz —también sin amoniaco— con acabado brillante y cuidado.',
   img='rubio-platino', gal=['rubio-platino', 'rubio-ondas', 'rubio-largo', 'mechas-castano', 'cobrizo-liso'], tags=['color'],
   intro=('De Brasil para España: rubios que enamoran', 'Las mechas se hacen a mano, con paciencia y precisión. Nuestras clientas destacan el trabajo <b>minucioso</b>, el brillo del resultado y que las mechas son una gran opción para disimular las canas con naturalidad.'),
   faq=[('¿Por qué las mechas tienen «precio mínimo»?', 'Porque el precio final depende del largo y la cantidad de pelo. Te lo confirmamos antes de empezar.'),
        ('¿Tenéis tinte sin amoniaco?', 'Sí: tinte de raíces sin amoniaco con lavado, más suave con el cuero cabelludo.'),
        ('¿Hacéis corrección de color?', 'Sí. Escríbenos por WhatsApp con una foto y te damos una valoración sin compromiso.'),
        ('¿Puedo combinar mechas y alisado?', 'Sí, es muy habitual. Te recomendamos el orden y el tiempo entre ambos servicios.')],
   steps=[('Consulta', 'Hablamos del tono que buscas y miramos fotos.'), ('Diagnóstico', 'Base, canas e historial químico.'), ('Técnica', 'Mechas, babylights o tinte, según el objetivo.'), ('Matiz', 'Ajustamos el tono para que brille.'), ('Acabado', 'Peinado y consejos de mantenimiento.')]),
 'cortes': dict(title='Cortes y peinados unisex en A Coruña · NM Francy’s', h1='Cortes <em>y peinados</em>', eyebrow='Peluquería unisex',
   lead='Cortes modernos y clásicos para mujer, caballero e infantil, lavado y peinado según tu largo y peinados para tus eventos.',
   img='corte-morena-ondas', gal=['corte-morena-ondas', 'rubio-ondas', 'salon-lavacabezas', 'rubio-largo'], tags=['pelo'],
   intro=('El corte que te pide tu pelo', 'Desde un bob en ángulo hasta una melena con capas: escuchamos lo que quieres y te asesoramos para que el corte funcione también en tu día a día. Somos peluquería <b>unisex</b>, así que toda la familia tiene sitio.'),
   faq=[('¿Qué opción de corte reservo?', 'En seco si vienes con el pelo limpio y no necesitas peinado; lavar y cortar si quieres lavado; y lavar, cortar y peinar para salir lista.'),
        ('¿Cortáis a hombres y niños?', 'Sí, somos peluquería unisex. Escríbenos por WhatsApp para el corte de caballero o infantil.'),
        ('¿Hacéis peinados para bodas o eventos?', 'Sí: ondas, recogidos y peinados de fiesta. Reserva con antelación por WhatsApp.')],
   steps=[('Escucha', 'Qué quieres, cómo te peinas y cuánto tiempo le dedicas.'), ('Lavado', 'Con masaje y productos según tu cabello.'), ('Corte', 'Técnica adaptada a tu tipo de pelo.'), ('Peinado', 'Secado y acabado a tu gusto.'), ('Consejos', 'Cómo mantenerlo entre visitas.')]),
 'unas': dict(title='Manicura, pedicura y Soft Gel en A Coruña · NM Francy’s', h1='Uñas <em>impecables</em>', eyebrow='Manicura y pedicura',
   lead='Manicura brasileña con cutículas perfectas, semipermanente, Rubber/Builder Gel, Soft Gel, acrílico y pedicura con spa de pies.',
   img='unas-rosa', gal=['unas-rosa', 'unas-nude', 'unas-rojas', 'unas-color', 'puesto-manicura'], tags=['unas'],
   intro=('La manicura brasileña, famosa por algo', 'Cutículas limpísimas, esmalte que dura y un acabado que «parece un milagro», como dice una de nuestras clientas. Trabajamos <b>gel, semipermanente, acrílico, acrygel, polygel y Soft Gel</b>, y decoración sencilla de uñas.'),
   faq=[('¿Qué diferencia hay entre semipermanente y Rubber/Builder Gel?', 'El semipermanente es color de larga duración sobre tu uña natural. El Rubber/Builder Gel añade una capa de refuerzo que ayuda a uñas finas o que se rompen.'),
        ('¿Puedo hacer mantenimiento de Soft Gel si me lo hice en otro sitio?', 'Se valora al llegar: si el producto está en buen estado se hace el mantenimiento; si no, una nueva aplicación.'),
        ('¿La pedicura incluye esmaltado?', 'Puedes elegir: sin pintar, spa de pies, pintado normal o semipermanente.')],
   steps=[('Retirada', 'Si llevas producto, lo retiramos con cuidado.'), ('Limado y forma', 'La forma que mejor te queda.'), ('Cutículas', 'El sello de la manicura brasileña.'), ('Color o refuerzo', 'Esmalte, semipermanente o gel.'), ('Hidratación', 'Aceite y crema final.')]),
 'cejas': dict(title='Laminado de cejas, lifting y extensiones de pestañas en A Coruña · NM Francy’s', h1='Cejas <em>y pestañas</em>', eyebrow='Con Thaís Teixeira · Beauty Dream Brows',
   lead='Diseño y laminado de cejas, lifting de pestañas con tinte y extensiones —clásicas, volumen brasileño, egipcio, ruso, Fox Eyes y Kim K— con 5,0 ★ en Booksy.',
   img='cejas-laminado-1', gal=['cejas-laminado-1', 'lifting-1', 'cejas-2', 'lifting-2', 'cejas-3', 'cejas-laminado-2', 'lifting-3', 'cejas-6', 'mirada-completa', 'cejas-9', 'lifting-4', 'cejas-10'], tags=['cejas', 'pestanas'],
   intro=('Una mirada diseñada para ti', '<b>Thaís Teixeira</b> es especialista en diseño de cejas: laminado, henna, lifting y extensiones de pestañas. Sus clientas destacan que aconseja, explica cada paso y se asegura de que estés cómoda en todo momento, con música suave y un ambiente muy acogedor.'),
   faq=[('¿Cada cuánto se repite el laminado de cejas?', 'Entre las 4 y 5 semanas puedes hacer el mantenimiento (20 €). Después de 5 semanas se recomienda un nuevo laminado completo.'),
        ('¿Y el lifting de pestañas?', 'Dentro de las 6 semanas puedes hacer el retoque de tinte y tratamiento (15 €). Pasadas 6 semanas, reserva un lifting completo.'),
        ('¿Cuándo puedo hacer relleno de extensiones?', 'Si conservas al menos un 40 % de las extensiones. Se valora antes del servicio; si no es posible, se realiza una nueva aplicación.'),
        ('¿Qué tipo de extensiones me conviene?', 'Clásicas 1:1 para un efecto natural; volumen brasileño o egipcio para más densidad; ruso, Fox Eyes o Kim K para un look más marcado. Thaís te asesora en la cita.')],
   steps=[('Estudio', 'Analizamos tu rostro y tu mirada.'), ('Diseño', 'Medidas y forma ideales para ti.'), ('Técnica', 'Laminado, lifting o extensiones.'), ('Nutrición', 'Tratamiento de reconstrucción e hidratación.'), ('Mantenimiento', 'Te decimos cuándo volver.')]),
 'facial': dict(title='Limpieza facial y depilación en A Coruña · NM Francy’s', h1='Facial <em>y depilación</em>', eyebrow='Estética',
   lead='Limpiezas faciales básica y profunda con alta frecuencia, y depilación con cera e hilo: rostro, axilas, brazos, piernas e ingles.',
   img='facial-collage', gal=['facial-collage', 'cabina-camilla', 'cabina-detalle', 'cabina-masaje'], tags=['facial'],
   intro=('Piel limpia, luminosa y equilibrada', 'Nuestra <b>limpieza facial profunda</b> incluye higienización, exfoliación profesional, vapor con apertura de poros, extracción de puntos negros, <b>alta frecuencia</b> antibacteriana, máscara personalizada y crema tratante. Para la depilación usamos cera y también hilo.'),
   faq=[('¿Qué limpieza facial elijo?', 'La básica es ideal como mantenimiento; la profunda, si tienes poros obstruidos o puntos negros, o hace tiempo que no te haces una.'),
        ('¿Cada cuánto conviene una limpieza facial?', 'Como orientación, una vez al mes o cada estación. Te aconsejamos según tu tipo de piel.'),
        ('¿Hacéis depilación brasileña?', 'Sí: ingles completo (todo) y también solo laterales.')],
   steps=[('Higiene', 'Limpieza y desmaquillado.'), ('Exfoliación', 'Renovación suave de la piel.'), ('Vapor y extracción', 'Poros limpios.'), ('Alta frecuencia', 'Acción antibacteriana (limpieza profunda).'), ('Máscara y crema', 'Calma e hidratación.')]),
 'masajes': dict(title='Masajes descontracturantes y relajantes en A Coruña · NM Francy’s', h1='Masajes <em>que transforman</em>', eyebrow='Bienestar',
   lead='Masajes descontracturantes, relajantes, adelgazantes, craneofaciales y de piernas, con la técnica brasileña de María en nuestra cabina privada.',
   img='cabina-masaje', gal=['cabina-masaje', 'cabina-camilla', 'cabina-detalle', 'recepcion'], tags=['masaje'],
   intro=('Unas manos que valen oro', 'Así lo describe una clienta. Nuestros masajes alivian tensiones, mejoran la circulación y aportan bienestar integral. Y al terminar, un té, un café o unos chocolatitos.'),
   faq=[('¿Cómo reservo un masaje?', 'Escríbenos por WhatsApp o llámanos al 660 854 871 y te damos hueco y precio.'),
        ('¿Qué masaje me conviene?', 'Descontracturante si tienes tensión o contracturas; relajante para desconectar; de piernas si las notas cansadas o pesadas.')],
   steps=[('Charla', 'Nos cuentas qué necesitas.'), ('Ambiente', 'Cabina privada con luz cálida.'), ('Masaje', 'Técnica adaptada a ti.'), ('Pausa', 'Un té o un café para terminar.'), ('Consejos', 'Para que el bienestar dure.')]),
}

def especialidad(k):
    c = CAT[k]; P = ESPEC_PAGES[k]
    m = min_cat(k)
    nserv = len(c[3])
    facts = f'<div><b>{"desde " + str(m) + " €" if m else "a medida"}</b>precio</div><div><b>{nserv}</b>servicios</div><div><b>4,8 ★</b>Google</div>'
    btns = f'<div class="btns">{"<a class=\"btn btn--gold\" href=\"#carta\">Ver precios y reservar</a>" if m else ""}<a class="btn {"btn--ghost" if m else "btn--wa"}" href="{wa_link("Hola NM Francy’s, quería información sobre " + c[1].lower())}" target="_blank" rel="noopener">{IC["wa"]}Consultar</a></div>'
    word, emo = {'alisados': ('Alisados', '✨'), 'color': ('Rubios', '🌟'), 'cortes': ('Cortes', '✂️'), 'unas': ('Uñas', '💅'), 'cejas': ('Mirada', '🦋'), 'facial': ('Piel', '🌿'), 'masajes': ('Relax', '🌸')}[k]
    chip = f'{emo} Desde <b>{m} €</b> · reserva online' if m else f'{emo} Precio a medida por WhatsApp'
    body = page_hero(P['eyebrow'], P['h1'], P['lead'], P['img'], f'<a href="servicios.html">Servicios</a><span>/</span><span>{c[1]}</span>', facts, btns,
                     word=word, deco=DECO[c[2]][:2], img2=P['gal'][1], chip=chip, seal_c='5,0★' if k == 'cejas' else '4,8★')
    it, tx = P['intro']
    gal = ''.join(f'<a href="assets/img/{g}.webp" data-lb><img src="assets/img/{g}.webp" alt="{c[1]} · trabajo realizado en NM Francy’s" loading="lazy"></a>' for g in P['gal'])
    body += f'''<section class="sec"><div class="wrap split"><div><span class="eyebrow">{c[1]}</span><h2>{it}</h2><p class="lead">{tx}</p>{('<div class="btns" style="margin-top:20px">' + bk_btn('', cls='btn', txt='Reservar cita') + '</div>') if m else ''}</div><div class="strip" data-lb-group>{gal}</div></div></section>'''
    if P.get('calc'):
        body += f'<section class="sec bg-nude"><div class="wrap">{calc_html()}</div></section>'
    body += f'''<section class="sec{'' if P.get('calc') else ' bg-nude'}" id="carta"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Precios</span><h2>Elige y <em>reserva</em></h2><p class="lead">{'Cada botón abre la agenda real directamente en ese servicio.' if m else 'Estos servicios se reservan por WhatsApp: te respondemos con hueco y precio.'}</p></div></div>{carta_html([k], finder=False, titulo=False)}</div></section>'''
    body += f'<section class="sec bg-ink"><div class="wrap"><div class="center" style="margin-bottom:50px"><span class="eyebrow c">Paso a paso</span><h2>Así es <em>tu cita</em></h2></div>{steps(P["steps"])}</div></section>'
    body += reviews_carousel(P['tags'], dark=False, titulo='Lo que dicen <em>tras su cita</em>')
    body += f'<section class="sec"><div class="wrap"><div class="center" style="margin-bottom:40px"><span class="eyebrow c">Dudas frecuentes</span><h2>{c[1]}: <em>preguntas</em></h2></div>{faq_html(P["faq"])}</div></section>'
    body += f'<section class="sec bg-nude"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Más especialidades</span><h2>Completa <em>tu visita</em></h2></div></div><div class="spec-grid">{spec_cards(k)}</div></div></section>'
    body += cta()
    write(c[2], head(P['title'], re.sub('<[^>]+>', '', P['lead'])[:155], c[2]) + header(c[2]) + body + footer())

# ---------- EL SALÓN
def el_salon():
    body = page_hero('Nuestra historia', 'Belleza, bienestar <em>y trato cercano</em>', 'NM Francy’s nace del sueño de Francys: traer a A Coruña la técnica brasileña y un trato que te haga sentir especial en cada visita.', 'fachada', '<span>El salón</span>',
                     facts='<div><b>4,8 ★</b>61 reseñas Google</div><div><b>4</b>profesionales</div><div><b>Unisex</b>peluquería y estética</div>',
                     word='Francy’s', deco=('a-colibri-bandera', 'a-monstera'), img2='recepcion', chip='☕ Café, té y <b>chocolatitos</b>')
    body += f'''<section class="sec"><img class="watermark" src="assets/img/mono-negro.png" alt=""><div class="wrap split"><div><span class="eyebrow">Quiénes somos</span><h2>Tu cabello, <em>en las mejores manos</em></h2>
<p>En <b>Peluquería NM Francy’s</b>, en la calle San Luis, 44, nos dedicamos al cuidado integral del cabello y la belleza, con tratamientos avanzados de técnica brasileña y una atención totalmente personalizada. Desde nuestra apertura nos hemos consolidado como un salón de referencia para quienes buscan resultados profesionales, bienestar y confianza.</p>
<p>Además de la peluquería, te ofrecemos manicura brasileña, cejas y pestañas, limpiezas faciales, depilación con hilo y cera y masajes corporales. Queremos que cada persona se sienta <b>especial y atendida</b>, en un ambiente acogedor lleno de bienestar.</p>
<p class="manifesto" style="font-size:1.7rem;margin-top:26px">“¡Tu belleza es <em>nuestro arte</em>!”</p></div>
<div class="photo-stack rv"><img class="p1" src="assets/img/salon-lavacabezas.webp" alt="Zona de peluquería" loading="lazy"><img class="p2" src="assets/img/puesto-manicura.webp" alt="Puesto de manicura" loading="lazy"><div class="tag"><b>Los Mallos</b>{N['ref']}</div></div></div></section>
<section class="sec bg-nude" id="equipo"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">El equipo</span><h2>Cuatro profesionales, <em>un mismo cuidado</em></h2><p class="lead">Nombres que nuestras clientas repiten en sus reseñas.</p></div></div>{team_html()}</div></section>
<section class="sec"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">El espacio</span><h2>Pensado para que <em>te relajes</em></h2></div></div>{bento()}{amen_html()}</div></section>
{reviews_carousel()}
<section class="sec"><div class="wrap">{visit_html()}</div></section>{cta()}'''
    write('el-salon.html', head('El salón y el equipo · NM Francy’s A Coruña', 'Conoce NM Francy’s: Francys, Nina, María y Thaís. Peluquería unisex y estética con técnica brasileña en Calle San Luis 44, A Coruña.', 'el-salon.html') + header('el-salon.html') + body + footer())

# ---------- GALERÍA
GAL = [('rubio-largo', 'pelo', 'Rubio largo'), ('cobrizo-liso', 'pelo', 'Cobrizo con alisado'), ('mechas-castano', 'pelo', 'Mechas en castaño'), ('rubio-platino', 'pelo', 'Rubio platino'),
       ('rubio-ondas', 'pelo', 'Rubio con ondas'), ('corte-morena-ondas', 'pelo', 'Corte con ondas'), ('unas-rosa', 'unas', 'Uñas rosa almendra'), ('unas-nude', 'unas', 'Nude con brillo'),
       ('unas-rojas', 'unas', 'Rojo clásico'), ('unas-color', 'unas', 'Uñas de colores'), ('cejas-laminado-1', 'cejas', 'Laminado de cejas'), ('lifting-1', 'cejas', 'Lifting de pestañas'),
       ('cejas-2', 'cejas', 'Diseño de cejas'), ('lifting-2', 'cejas', 'Lifting con tinte'), ('cejas-3', 'cejas', 'Cejas definidas'), ('cejas-4', 'cejas', 'Cejas laminadas'),
       ('cejas-5', 'cejas', 'Diseño de cejas'), ('cejas-6', 'cejas', 'Cejas y mirada'), ('cejas-7', 'cejas', 'Laminado'), ('cejas-laminado-2', 'cejas', 'Laminado de cejas'),
       ('cejas-8', 'cejas', 'Cejas'), ('lifting-3', 'cejas', 'Lifting de pestañas'), ('cejas-9', 'cejas', 'Cejas naturales'), ('cejas-10', 'cejas', 'Cejas'),
       ('lifting-4', 'cejas', 'Pestañas'), ('mirada-completa', 'cejas', 'Mirada completa'), ('facial-collage', 'estetica', 'Limpieza facial'),
       ('recepcion', 'salon', 'Recepción'), ('salon-lavacabezas', 'salon', 'Zona de peluquería'), ('puesto-manicura', 'salon', 'Puesto de manicura'), ('cabina-masaje', 'salon', 'Cabina de masajes'),
       ('cabina-camilla', 'salon', 'Cabina de estética'), ('cabina-detalle', 'salon', 'Detalle de la cabina'), ('fachada', 'salon', 'Fachada')]

def galeria():
    cats = [('all', 'Todo'), ('pelo', 'Pelo'), ('unas', 'Uñas'), ('cejas', 'Cejas y pestañas'), ('estetica', 'Facial'), ('salon', 'El salón')]
    chips = ''.join(f'<button class="chip{" on" if k == "all" else ""}" data-f="{k}">{t}</button>' for k, t in cats)
    items = ''.join(f'<a href="assets/img/{f}.webp" data-lb data-cat="{c}"><img src="assets/img/{f}.webp" alt="{t}" loading="lazy"><span>{t}</span></a>' for f, c, t in GAL)
    body = page_hero('Galería', 'Trabajos <em>reales</em>', f'{len(GAL)} fotos de trabajos y del salón, publicadas por NM Francy’s y su equipo. Sin bancos de imágenes.', 'rubio-ondas', '<span>Galería</span>',
                     word='Galería', deco=('a-maracuya', 'a-mano'), img2='unas-nude', chip=f'📸 <b>{len(GAL)}</b> fotos reales')
    body += f'<section class="sec--tight"><div class="wrap"><div class="gal-filter" data-gal-filter>{chips}</div><div class="gal" data-gal data-lb-group>{items}</div><p class="center" style="margin-top:30px"><a class="btn btn--ghost" href="{N["ig"]}" target="_blank" rel="noopener">{IC["ig"]}Más trabajos en Instagram</a></p></div></section>'
    body += instagram_html() + cta()
    write('galeria.html', head('Galería · NM Francy’s A Coruña', 'Fotos reales de alisados, rubios, uñas, cejas, pestañas y del salón NM Francy’s en A Coruña.', 'galeria.html') + header('galeria.html') + body + footer())

# ---------- OPINIONES
def opiniones():
    tags = [('all', 'Todas'), ('Google', 'Google'), ('Booksy', 'Booksy'), ('alisado', 'Alisados'), ('color', 'Color'), ('pelo', 'Peluquería'), ('unas', 'Uñas'), ('cejas', 'Cejas'), ('pestanas', 'Pestañas'), ('facial', 'Facial'), ('masaje', 'Masajes')]
    chips = ''.join(f'<button class="chip{" on" if k == "all" else ""}" data-f="{k}">{t}</button>' for k, t in tags)
    bars = ''.join(f'<div><span>{s}</span><i style="--w:{w}%"></i><span>{n}</span></div>' for s, n, w in [(5, 58, 95), (4, 0, 0), (3, 0, 0), (2, 1, 2), (1, 2, 3)])
    body = page_hero('Opiniones', 'Lo que dicen <em>de nosotras</em>', 'Reseñas reales de Google y de Booksy, tal como las escribieron nuestras clientas.', 'mechas-castano', '<span>Opiniones</span>',
                     facts='<div><b>4,8 ★</b>Google · 61</div><div><b>5,0 ★</b>Booksy · 31</div><div><b>4,7 ★</b>Páxinas Galegas</div>',
                     word='Gracias', deco=('a-laurel', 'a-colibri'), img2='lifting-1', chip='💬 <b>92</b> reseñas reales')
    body += f'''<section class="sec--tight"><div class="wrap"><div class="kpis rv"><div><b>4,8 ★</b><span>Google · 61 reseñas</span><div class="bars" style="margin-top:12px">{bars}</div></div><div><b>5,0 ★</b><span>Booksy · 31 reseñas verificadas, todas de 5 estrellas</span></div><div><b>4,7 ★</b><span>Páxinas Galegas · más de 60 valoraciones</span></div></div>
<div class="chips" data-rv-filter style="margin:40px 0 24px;justify-content:center">{chips}</div><div class="rv-grid" data-rv-list>{''.join(review(r) for r in RES['lista'])}</div>
<p class="center" style="margin-top:20px"><a class="btn btn--ghost" href="{N['maps']}" target="_blank" rel="noopener">Ver todas en Google</a> <a class="btn btn--ghost" href="{N['booksy']}" target="_blank" rel="noopener">Ver en Booksy</a></p></div></section>'''
    body += cta('¿Te sumas a <em>nuestras clientas</em>?')
    write('opiniones.html', head('Opiniones · NM Francy’s A Coruña · 4,8★ en Google', 'Reseñas reales de NM Francy’s: 4,8★ en Google (61) y 5,0★ en Booksy (31). Alisados, mechas, uñas, cejas, pestañas y masajes.', 'opiniones.html') + header('opiniones.html') + body + footer())

# ---------- RESERVAR
def reservar():
    body = page_hero('Reserva online', 'Reserva <em>sin salir de aquí</em>', 'La agenda oficial del salón, en tiempo real: elige servicio, profesional, día y hora y recibe la confirmación al momento.', 'recepcion', '<span>Reservar</span>',
                     facts='<div><b>24 h</b>agenda abierta</div><div><b>' + str(n_servicios()) + '</b>opciones</div><div><b>SMS</b>confirmación</div>',
                     word='Reserva', deco=('a-ipe', 'a-orquidea'), img2='unas-color', chip='⚡ Confirmación <b>inmediata</b>')
    body += f'''<section class="sec--tight"><div class="wrap split" style="align-items:start"><div class="bk-inline" data-booksy-inline data-src="{E(N['widget'])}"></div>
<div><span class="eyebrow">Para que todo fluya</span><h2 style="font-size:2.2rem">Antes de <em>tu cita</em></h2><div class="care">
<div><b>1</b><span><h4>Elige el servicio exacto</h4><p>En alisados elige el largo de tu pelo; en mechas el precio es mínimo y se confirma en el salón.</p></span></div>
<div><b>2</b><span><h4>Mantenimientos</h4><p>Laminado: 4–5 semanas. Lifting: 6 semanas. Relleno de pestañas: si conservas el 40 %.</p></span></div>
<div><b>3</b><span><h4>Menores</h4><p>Los menores de 18 años necesitan autorización de su madre, padre o tutor legal.</p></span></div>
<div><b>4</b><span><h4>¿Algo especial?</h4><p>Masajes, extensiones, color fantasía o peinados de evento: escríbenos por WhatsApp.</p></span></div></div>
<div class="btns" style="margin-top:24px"><a class="btn btn--wa" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener">{IC['wa']}WhatsApp</a><a class="btn btn--ghost" href="tel:{N['tel_e164']}">{IC['tel']}{N['tel']}</a></div></div></div></section>
<section class="sec bg-nude"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">O ve directa</span><h2>Reserva un <em>servicio concreto</em></h2></div></div>{carta_html()}</div></section>{cta()}'''
    write('reservar.html', head('Reservar cita online · NM Francy’s A Coruña', 'Reserva tu cita en NM Francy’s con la agenda online en tiempo real: alisados, color, uñas, cejas, pestañas, facial y depilación.', 'reservar.html') + header('reservar.html') + body + footer())

# ---------- CONTACTO
def contacto():
    body = page_hero('Contacto', '¡Te <em>esperamos</em>!', 'Estamos en una zona accesible de A Coruña, en el barrio de Los Mallos. Llámanos, escríbenos o reserva online.', 'salon-lavacabezas', '<span>Contacto</span>',
                     facts=f'<div><b>{N["tel"]}</b>teléfono y WhatsApp</div><div><b>San Luis, 44</b>Los Mallos</div>',
                     word='Hola', deco=('a-colibri-bandera', 'a-helecho'), img2='fachada', chip='📍 Calle <b>San Luis, 44</b>')
    body += f'''<section class="sec--tight"><div class="wrap">{visit_html()}</div></section>
<section class="sec bg-nude"><div class="wrap"><div class="cards">
<article class="card"><span class="ic">{IC['wa']}</span><h3>WhatsApp</h3><p>La forma más rápida: te respondemos con hueco y precio.</p><div class="ft"><b>{N['tel']}</b><a class="btn btn--sm btn--wa" href="{wa_link('Hola NM Francy’s, quería pedir cita')}" target="_blank" rel="noopener">Escribir</a></div></article>
<article class="card"><span class="ic">{IC['cal']}</span><h3>Reserva online</h3><p>Agenda en tiempo real, abierta 24 horas, con confirmación inmediata.</p><div class="ft"><b>24 h</b>{bk_btn('')}</div></article>
<article class="card"><span class="ic">{IC['ig']}</span><h3>Instagram</h3><p>Trabajos, novedades y promociones. También por mensaje directo.</p><div class="ft"><b>@{N['ig_user']}</b><a class="btn btn--sm btn--ghost" href="{N['ig']}" target="_blank" rel="noopener">Seguir</a></div></article>
</div></div></section>
<section class="sec"><div class="wrap"><div class="center" style="margin-bottom:40px"><span class="eyebrow c">Preguntas frecuentes</span><h2>Antes de <em>venir</em></h2></div>{faq_html(FAQ_GEN)}</div></section>{cta()}'''
    write('contacto.html', head('Contacto · NM Francy’s · Calle San Luis 44, A Coruña', 'Contacto de NM Francy’s: Calle San Luis 44, 15007 A Coruña. Teléfono y WhatsApp 660 854 871. Horario y cómo llegar.', 'contacto.html') + header('contacto.html') + body + footer())

def aviso():
    body = page_hero('Información legal', 'Aviso legal <em>y privacidad</em>', 'Datos del titular tomados del aviso legal de la web actual.', None, '<span>Aviso legal</span>', word='Legal', deco=('a-agua', 'a-helecho'))
    body += f'''<section class="sec--tight"><div class="wrap legal"><h2>Titular</h2><p>El titular de este sitio web es <b>Ana Francisca dos Santos</b>, con domicilio en Calle San Luis 44, 15007 A Coruña (España). Contacto: {N['tel']} · {N['mail']}.</p>
<h2>Propiedad intelectual</h2><p>El acceso al sitio es gratuito. Todo el contenido (textos, fotografías y logotipo) es propiedad de su titular. Cualquier uso contrario a la normativa de propiedad intelectual será perseguido conforme a la legislación vigente.</p>
<h2>Reservas</h2><p>Las reservas online se gestionan a través de Booksy, plataforma que actúa como intermediaria. El salón es el único responsable de la prestación del servicio.</p>
<h2>Privacidad</h2><p>Los datos que nos facilites por teléfono, WhatsApp o correo se usarán únicamente para gestionar tu cita y responder a tus consultas. Puedes ejercer tus derechos de acceso, rectificación y supresión escribiendo a {N['mail']}.</p>
<h2>Cookies</h2><p>Esta web no instala cookies propias de análisis. Los servicios incrustados (agenda de Booksy y mapa de Google) pueden instalar las suyas al usarlos.</p>
<p class="note">Texto orientativo para la propuesta: debe revisarse antes de publicar la web.</p></div></section>'''
    write('aviso-legal.html', head('Aviso legal · NM Francy’s', 'Aviso legal y política de privacidad de Peluquería NM Francy’s.', 'aviso-legal.html') + header('aviso-legal.html') + body + footer())

index(); servicios()
for k in CAT: especialidad(k)
el_salon(); galeria(); opiniones(); reservar(); contacto(); aviso()
print('páginas:', len(PAGES), '· opciones reservables:', n_servicios())
import subprocess, sys
subprocess.run([sys.executable, '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'i18n.py')], check=True)
