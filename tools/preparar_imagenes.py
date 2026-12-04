"""Prepara las fotos reales (web actual + Booksy) para la demo → assets/img/*.webp
Uso: python -X utf8 tools/preparar_imagenes.py"""
import os, glob
from PIL import Image, ImageOps

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.chdir(RAIZ)
R = '_rescate'
OUT = 'assets/img'
os.makedirs(OUT, exist_ok=True)

def b(pref):
    return glob.glob(f'{R}/booksy_img/{pref}_*')[0]

MAPA = {
    # web actual (fotos propias del salón)
    'unas-color': f'{R}/web_img/2025-07-02-1920w.webp',
    'unas-rojas': f'{R}/web_img/23dc12c6-80c2-4e29-ab84-c007cb9b08fb-1920w.webp',
    'corte-morena-ondas': f'{R}/web_img/26c30530-18e7-4e05-902b-2fbaab7f01ab-1920w.webp',
    'unas-rosa': f'{R}/web_img/270a68ee-9642-44d9-ad91-193bb7a5568a-1920w.jpg',
    'unas-nude': f'{R}/web_img/c8e3032d-9273-47ce-8770-25cd1c9f60aa-1920w.webp',
    'salon-lavacabezas': f'{R}/web_img/contenido_web_1-640h.webp',
    'cabina-masaje': f'{R}/web_img/contenido_web_2-1920w.webp',
    'puesto-manicura': f'{R}/web_img/contenido_web_3-640h.webp',
    'recepcion': f'{R}/web_img/contenido_web_4-1920w.webp',
    'cabina-camilla': f'{R}/web_img/contenido_web_5-640h.webp',
    'cabina-detalle': f'{R}/web_img/contenido_web_6-640h.webp',
    'fachada': f'{R}/web_img/contenido_web_7-640h.webp',
    'rubio-largo': f'{R}/web_img/trabajo_peluqueria_1-1920w.webp',
    'cobrizo-liso': f'{R}/web_img/trabajo_peluqueria_2-1920w.webp',
    'mechas-castano': f'{R}/web_img/trabajo_peluqueria_3-1920w.webp',
    'rubio-platino': f'{R}/web_img/trabajo_peluqueria_4-1920w.webp',
    'rubio-ondas': f'{R}/web_img/trabajo_peluqueria_5-1920w.webp',
    # Booksy (trabajos de Thaís en el salón)
    'cejas-laminado-1': b('03'),
    'facial-collage': b('04'),
    'cejas-2': b('05'),
    'cejas-3': b('06'),
    'cejas-4': b('07'),
    'thais-beauty-dream': b('08'),
    'lifting-1': b('21'),
    'cejas-5': b('22'),
    'lifting-2': b('23'),
    'cejas-6': b('24'),
    'combo-mirada': b('25'),
    'cejas-7': b('26'),
    'cejas-laminado-2': b('27'),
    'cejas-8': b('28'),
    'lifting-3': b('29'),
    'cejas-9': b('30'),
    'cejas-10': b('31'),
    'lifting-4': b('32'),
    'mirada-completa': b('33'),
}

def guarda(src, nombre, ancho=1200):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert('RGB')
    if im.width > ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    im.save(f'{OUT}/{nombre}.webp', quality=82, method=6)
    return im.size

tam = {}
for n, s in MAPA.items():
    tam[n] = guarda(s, n)
    print(n, tam[n])

# Logotipo: monograma negro sobre nude → PNG transparente en negro y en crema
logo = Image.open(f'{R}/web_img/logo_web_1-1920w.jpg').convert('L')
alpha = logo.point(lambda v: max(0, min(255, int((200 - v) * 255 / 150))))
bbox = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
alpha = alpha.crop(bbox)
for nombre, col in (('logo-negro', (24, 20, 18)), ('logo-crema', (246, 236, 226)), ('logo-oro', (176, 133, 96))):
    im = Image.new('RGBA', alpha.size, col + (0,))
    im.putalpha(alpha)
    im.save(f'{OUT}/{nombre}.png', optimize=True)
print('logo', alpha.size)

# Favicon y apple-touch
fav = Image.new('RGBA', (256, 256), (233, 219, 208, 255))
m = Image.open(f'{OUT}/logo-negro.png'); m.thumbnail((200, 200))
fav.paste(m, ((256 - m.width) // 2, (256 - m.height) // 2), m)
fav.save(f'{OUT}/favicon.png'); fav.resize((180, 180)).save(f'{OUT}/apple-touch-icon.png')

# Imagen para compartir (1200x630): logo, servicios y dirección → tools/og_imagen.py
import runpy; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'og_imagen.py'))

import json
json.dump(tam, open('data/imagenes.json', 'w', encoding='utf-8'), indent=1)
print('ok', len(tam))
