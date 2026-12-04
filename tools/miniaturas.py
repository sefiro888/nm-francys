"""Miniaturas ligeras (560 px de ancho) de las fotos que se ven pequeñas en las portadas: assets/img/h/*.webp

    python -X utf8 tools/miniaturas.py

Las columnas en movimiento y los arcos mostraban fotos de 1000-1200 px en tamaños de ~250 px; decodificarlas
a tamaño completo gasta memoria y provoca tirones al hacer scroll.
"""
import os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, 'assets', 'img')
OUT = os.path.join(IMG, 'h')
os.makedirs(OUT, exist_ok=True)
FOTOS = ['rubio-platino', 'unas-nude', 'cobrizo-liso', 'lifting-2', 'unas-rojas', 'rubio-ondas', 'combo-mirada', 'corte-morena-ondas',
         'mechas-castano', 'unas-rosa', 'rubio-largo', 'cejas-laminado-2', 'cabina-masaje']
total = 0
for n in FOTOS:
    im = Image.open(os.path.join(IMG, n + '.webp')).convert('RGB')
    if im.width > 560:
        im = im.resize((560, round(im.height * 560 / im.width)), Image.LANCZOS)
    p = os.path.join(OUT, n + '.webp')
    im.save(p, quality=80, method=6)
    total += os.path.getsize(p)
print(len(FOTOS), 'miniaturas', total // 1024, 'KB')
