"""Vídeo de fondo para la cabecera del inicio, hecho con las fotos reales del salón.

    python -X utf8 tools/hacer_video.py

Tres columnas verticales (1920×1080) que cambian de foto con fundidos suaves y un zoom lento.
Bucle perfecto de 20 s. Salida: assets/video/hero.mp4 (1080p, escritorio), hero-movil.mp4 (720×1280 vertical) y los pósters en assets/img/
"""
import os, subprocess, sys
import numpy as np
from PIL import Image
import imageio_ffmpeg

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, 'assets', 'img')
VID = os.path.join(BASE, 'assets', 'video')
os.makedirs(VID, exist_ok=True)

W, H, FPS, DUR, SEG, FADE = 1920, 1080, 24, 20, 5.0, 1.4
CW = W // 3
COLS = [
    (['rubio-largo', 'mechas-castano', 'cobrizo-liso', 'rubio-ondas'], 0.0),
    (['unas-rosa', 'lifting-2', 'unas-nude', 'combo-mirada'], 1.7),
    (['corte-morena-ondas', 'rubio-platino', 'unas-rojas', 'cejas-laminado-2'], 3.3),
]
# punto de interés vertical (0 arriba, 1 abajo) para recortar mejor cada foto
FOCO = {'rubio-largo': .35, 'mechas-castano': .4, 'cobrizo-liso': .4, 'rubio-ondas': .4, 'unas-rosa': .5, 'lifting-2': .5,
        'unas-nude': .5, 'combo-mirada': .5, 'corte-morena-ondas': .35, 'rubio-platino': .4, 'unas-rojas': .5, 'cejas-laminado-2': .5}
ZOOM = 0.13


def cargar(n):
    im = Image.open(os.path.join(IMG, n + '.webp')).convert('RGB')
    # cubrir la columna con margen para el zoom
    s = max(CW * (1 + ZOOM) / im.width, H * (1 + ZOOM) / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS), n


def recorte(src, u, n):
    """Columna CW×H de la foto en el instante u (0..1) de su tramo: zoom lento hacia dentro."""
    im = src
    z = 1 + ZOOM * (1 - u)                 # empieza ampliada y se aleja suavemente
    cw, ch = CW * z, H * z
    cx = im.width / 2
    cy = min(max(im.height * FOCO[n], ch / 2), im.height - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return np.asarray(im.transform((CW, H), Image.EXTENT, box, Image.BICUBIC), dtype=np.float32)


def frame(t, cache):
    out = np.empty((H, W, 3), dtype=np.float32)
    for c, (nombres, off) in enumerate(COLS):
        tc = (t + off) % DUR
        i = int(tc // SEG) % len(nombres)
        u = (tc % SEG) / SEG
        a = recorte(cache[nombres[i]], u, nombres[i])
        resto = SEG - (tc % SEG)
        if resto < FADE:                    # fundido hacia la siguiente foto
            k = 1 - resto / FADE
            k = k * k * (3 - 2 * k)
            j = (i + 1) % len(nombres)
            b = recorte(cache[nombres[j]], 0.0, nombres[j])
            a = a * (1 - k) + b * k
        out[:, c * CW:(c + 1) * CW] = a
    # separación fina entre columnas
    for c in (1, 2):
        out[:, c * CW - 1:c * CW + 1] *= 0.55
    # viñeta suave para que se vea «cine»
    return out


def main():
    cache = {}
    for nombres, _ in COLS:
        for n in nombres:
            cache[n] = cargar(n)[0]
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    vig = vig[..., None].astype(np.float32)
    rng = np.random.default_rng(7)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    destino = os.path.join(VID, 'hero.mp4')
    cmd = [ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', destino]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(FPS * DUR):
        fr = frame(f / FPS, cache) * vig
        fr += rng.normal(0, 0.0, (H, W, 1)).astype(np.float32)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
        if f == FPS:                         # póster = fotograma a 1 s
            Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).save(os.path.join(IMG, 'hero-poster.jpg'), quality=82, optimize=True, progressive=True)
        if f % 48 == 0:
            print(f, '/', FPS * DUR, flush=True)
    p.stdin.close(); p.wait()
    print('hero.mp4', os.path.getsize(destino) // 1024, 'KB')
    movil(cache)


def movil(cache):
    """Versión vertical 720×1280 para móviles: una foto a pantalla completa cada vez (si no, el recorte horizontal solo dejaría ver la columna central)."""
    MW, MH, DUR2, SEG2, FADE2 = 720, 1280, 24, 3.0, 1.0
    fotos = ['rubio-largo', 'unas-rosa', 'corte-morena-ondas', 'mechas-castano', 'unas-nude', 'rubio-platino', 'lifting-2', 'cobrizo-liso']
    src = {}
    for n in fotos:
        im = Image.open(os.path.join(IMG, n + '.webp')).convert('RGB')
        sc = max(MW * (1 + ZOOM) / im.width, MH * (1 + ZOOM) / im.height)
        src[n] = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)

    def rec(n, u):
        im = src[n]; z = 1 + ZOOM * (1 - u)
        cw, ch = MW * z, MH * z
        cy = min(max(im.height * FOCO.get(n, .45), ch / 2), im.height - ch / 2)
        return np.asarray(im.transform((MW, MH), Image.EXTENT, (im.width / 2 - cw / 2, cy - ch / 2, im.width / 2 + cw / 2, cy + ch / 2), Image.BICUBIC), dtype=np.float32)

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    destino = os.path.join(VID, 'hero-movil.mp4')
    p = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{MW}x{MH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '26', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', destino], stdin=subprocess.PIPE)
    for f in range(FPS * DUR2):
        t = f / FPS
        i = int(t // SEG2) % len(fotos); u = (t % SEG2) / SEG2
        a = rec(fotos[i], u)
        resto = SEG2 - (t % SEG2)
        if resto < FADE2:
            k = 1 - resto / FADE2; k = k * k * (3 - 2 * k)
            a = a * (1 - k) + rec(fotos[(i + 1) % len(fotos)], 0.0) * k
        if f == FPS:
            Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(IMG, 'hero-poster-movil.jpg'), quality=80, optimize=True, progressive=True)
        p.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print('hero-movil.mp4', os.path.getsize(destino) // 1024, 'KB')


if __name__ == '__main__':
    main()
