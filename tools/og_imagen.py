"""Imagen para compartir (WhatsApp, Facebook, Telegram…): assets/img/og.jpg, 1200x630.

    python -X utf8 tools/og_imagen.py

El logo va centrado para que también se vea entero cuando WhatsApp recorta la miniatura en cuadrado.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, 'assets', 'img')
DECO = os.path.join(BASE, 'assets', 'deco')
W, H = 1200, 630
NUDE, NUDE2 = (240, 228, 218), (226, 207, 193)
TINTA, ORO = (40, 32, 28), (160, 118, 84)

# Fondo nude con un degradado radial suave
im = Image.new('RGB', (W, H), NUDE2)
luz = Image.new('L', (W, H), 0)
ImageDraw.Draw(luz).ellipse((W / 2 - 560, H / 2 - 430, W / 2 + 560, H / 2 + 400), fill=255)
im.paste(Image.new('RGB', (W, H), NUDE), (0, 0), luz.filter(ImageFilter.GaussianBlur(160)))


def acuarela(nombre, alto, pos, opacidad, espejo=False):
    a = Image.open(os.path.join(DECO, nombre)).convert('RGBA')
    if espejo:
        a = a.transpose(Image.FLIP_LEFT_RIGHT)
    a = a.resize((round(a.width * alto / a.height), alto), Image.LANCZOS)
    a.putalpha(a.getchannel('A').point(lambda v: int(v * opacidad)))
    im.paste(a, pos, a)


acuarela('a-monstera.webp', 420, (-90, 300), .55)
acuarela('a-ipe.webp', 360, (W - 250, -60), .55, espejo=True)
acuarela('a-colibri.webp', 150, (W - 230, H - 190), .7)

# Marco fino dorado
d = ImageDraw.Draw(im)
d.rectangle((26, 26, W - 27, H - 27), outline=ORO, width=2)
d.rectangle((36, 36, W - 37, H - 37), outline=ORO + (0,), width=1)

# Logo
logo = Image.open(os.path.join(IMG, 'logo-negro.png')).convert('RGBA')
alto = 372
logo = logo.resize((round(logo.width * alto / logo.height), alto), Image.LANCZOS)
im.paste(logo, ((W - logo.width) // 2, 62), logo)


SIMB = ImageFont.truetype('C:/Windows/Fonts/seguisym.ttf', 21)


def texto(y, t, f, col, espacio=0):
    fu = lambda c: SIMB if c == '★' else f
    ancho = sum(d.textlength(c, font=fu(c)) for c in t) + espacio * (len(t) - 1)
    x = (W - ancho) / 2
    for c in t:
        d.text((x, y + (-1 if c == '★' else 0)), c, font=fu(c), fill=col)
        x += d.textlength(c, font=fu(c)) + espacio


FONTS = 'C:/Windows/Fonts/'
f1 = ImageFont.truetype(FONTS + 'georgiai.ttf', 31)
f2 = ImageFont.truetype(FONTS + 'georgia.ttf', 21)
texto(462, 'Alisados · Color · Uñas · Cejas · Pestañas · Masajes', f1, TINTA)
d.line((W / 2 - 60, 517, W / 2 + 60, 517), fill=ORO, width=1)
texto(534, 'CALLE SAN LUIS 44 · A CORUÑA  ·  ★ 4,8 EN GOOGLE', f2, ORO, espacio=2.2)

im.save(os.path.join(IMG, 'og.jpg'), quality=88, optimize=True, progressive=True)
print('og.jpg', im.size, os.path.getsize(os.path.join(IMG, 'og.jpg')) // 1024, 'KB')
