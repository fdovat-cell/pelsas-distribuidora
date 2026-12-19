#!/usr/bin/env python3
# Baja las fotos de los 26 soportes de Mancru y las deja en las 2 carpetas, con el codigo como nombre:
#   img/ACC######.webp         (catalogo)
#   img-ipad/p/ACC######.jpg   (iPad, JPG de ~500 px)
# Uso: correrlo parado en la carpeta de pelsas-distribuidora:  python3 fotos_mancru.py
# Necesita Pillow:  pip install pillow   (o: sudo apt install python3-pil)
# Las fotos que ya existen se saltean. Si alguna falla, lo avisa al final y se puede volver a correr.
# Si mancru.com bloquea la descarga (Error 403): guardar la foto a mano desde el navegador
# en la carpeta  fotos_manual/  con el codigo como nombre (ej. ACC010970.jpg o .png) y volver a correr.
import io, os, sys, urllib.request
from PIL import Image

FOTOS = {
    'ACC010978': ('https://www.mancru.com/imgs/productos/productos32_57185.jpg', 'https://www.mancru.com/imgs/productos/productos31_57185.jpg'),
    'ACC017599': ('https://www.mancru.com/imgs/productos/productos32_74838.jpg', 'https://www.mancru.com/imgs/productos/productos31_74838.jpg'),
    'ACC012426': ('https://www.mancru.com/imgs/productos/productos32_59308.jpg', 'https://www.mancru.com/imgs/productos/productos31_59308.jpg'),
    'ACC004291': ('https://www.mancru.com/imgs/productos/productos32_79454.jpg', 'https://www.mancru.com/imgs/productos/productos31_79454.jpg'),
    'ACC017600': ('https://www.mancru.com/imgs/productos/productos32_74944.jpg', 'https://www.mancru.com/imgs/productos/productos31_74944.jpg'),
    'ACC022483': ('https://www.mancru.com/imgs/productos/productos32_89313.jpg', 'https://www.mancru.com/imgs/productos/productos31_89313.jpg'),
    'ACC009983': ('https://www.mancru.com/imgs/productos/productos32_48290.png', 'https://www.mancru.com/imgs/productos/productos31_48290.png'),
    'ACC021745': ('https://www.mancru.com/imgs/productos/productos32_87137.jpg', 'https://www.mancru.com/imgs/productos/productos31_87137.jpg'),
    'ACC014574': ('https://www.mancru.com/imgs/productos/productos32_66104.jpg', 'https://www.mancru.com/imgs/productos/productos31_66104.jpg'),
    'ACC009882': ('https://www.mancru.com/imgs/productos/productos32_48289.png', 'https://www.mancru.com/imgs/productos/productos31_48289.png'),
    'ACC015951': ('https://www.mancru.com/imgs/productos/productos32_69303.png', 'https://www.mancru.com/imgs/productos/productos31_69303.png'),
    'ACC015952': ('https://www.mancru.com/imgs/productos/productos32_69300.png', 'https://www.mancru.com/imgs/productos/productos31_69300.png'),
    'ACC020454': ('https://www.mancru.com/imgs/productos/productos32_83069.jpg', 'https://www.mancru.com/imgs/productos/productos31_83069.jpg'),
    'ACC019181': ('https://www.mancru.com/imgs/productos/productos32_78538.jpg', 'https://www.mancru.com/imgs/productos/productos31_78538.jpg'),
    'ACC005410': ('https://www.mancru.com/imgs/productos/productos32_71520.png', 'https://www.mancru.com/imgs/productos/productos31_71520.png'),
    'ACC009884': ('https://www.mancru.com/imgs/productos/productos32_48286.png', 'https://www.mancru.com/imgs/productos/productos31_48286.png'),
    'ACC020455': ('https://www.mancru.com/imgs/productos/productos32_83076.jpg', 'https://www.mancru.com/imgs/productos/productos31_83076.jpg'),
    'ACC017597': ('https://www.mancru.com/imgs/productos/productos32_74948.jpg', 'https://www.mancru.com/imgs/productos/productos31_74948.jpg'),
    'ACC019333': ('https://www.mancru.com/imgs/productos/productos32_79596.jpg', 'https://www.mancru.com/imgs/productos/productos31_79596.jpg'),
    'ACC019180': ('https://www.mancru.com/imgs/productos/productos32_78530.jpg', 'https://www.mancru.com/imgs/productos/productos31_78530.jpg'),
    'ACC015950': ('https://www.mancru.com/imgs/productos/productos32_91593.jpg', 'https://www.mancru.com/imgs/productos/productos31_91593.jpg'),
    'ACC017245': ('https://www.mancru.com/imgs/productos/productos32_71921.jpg', 'https://www.mancru.com/imgs/productos/productos31_71921.jpg'),
    'ACC019327': ('https://www.mancru.com/imgs/productos/productos32_79565.jpg', 'https://www.mancru.com/imgs/productos/productos31_79565.jpg'),
    'ACC029460': ('https://www.mancru.com/imgs/productos/productos32_91519.jpg', 'https://www.mancru.com/imgs/productos/productos31_91519.jpg'),
    'ACC018342': ('https://www.mancru.com/imgs/productos/productos32_79446.jpg', 'https://www.mancru.com/imgs/productos/productos31_79446.jpg'),
    'ACC019661': ('https://www.mancru.com/imgs/productos/productos32_80337.jpg', 'https://www.mancru.com/imgs/productos/productos31_80337.jpg'),
}

WEBP_MAX, WEBP_Q = 600, 82
JPG_MAX, JPG_Q = 500, 85
UA = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0',
    'Referer': 'https://www.mancru.com/',
    'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
    'Accept-Language': 'es-UY,es;q=0.9',
}
MANUAL = 'fotos_manual'

def manual(codigo):
    for ext in ('jpg', 'jpeg', 'png', 'webp'):
        ruta = os.path.join(MANUAL, codigo + '.' + ext)
        if os.path.exists(ruta):
            with open(ruta, 'rb') as f:
                return f.read()
    return None

def bajar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def procesar(datos, codigo, dir_webp='img', dir_jpg=os.path.join('img-ipad', 'p')):
    os.makedirs(dir_webp, exist_ok=True)
    os.makedirs(dir_jpg, exist_ok=True)
    im = Image.open(io.BytesIO(datos))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        fondo = Image.new('RGB', im.size, (255, 255, 255))
        fondo.paste(im, mask=im.split()[-1])
        im = fondo
    else:
        im = im.convert('RGB')
    w = im.copy(); w.thumbnail((WEBP_MAX, WEBP_MAX), Image.LANCZOS)
    w.save(os.path.join(dir_webp, codigo + '.webp'), 'WEBP', quality=WEBP_Q)
    j = im.copy(); j.thumbnail((JPG_MAX, JPG_MAX), Image.LANCZOS)
    j.save(os.path.join(dir_jpg, codigo + '.jpg'), 'JPEG', quality=JPG_Q, optimize=True)

def main():
    fallaron = []
    for codigo, (url, alterna) in FOTOS.items():
        if os.path.exists(os.path.join('img', codigo + '.webp')) and os.path.exists(os.path.join('img-ipad', 'p', codigo + '.jpg')):
            print('ya estaba:', codigo); continue
        ok = False
        datos = manual(codigo)
        if datos:
            try:
                procesar(datos, codigo)
                print('ok (manual):', codigo); continue
            except Exception as e:
                print('  fallo manual', codigo, e)
        for u in (url, alterna):
            if not u: continue
            try:
                procesar(bajar(u), codigo)
                print('ok:', codigo); ok = True; break
            except Exception as e:
                print('  fallo', codigo, u, e)
        if not ok: fallaron.append(codigo)
    print('Listo.', 'Fallaron: ' + ', '.join(fallaron) if fallaron else 'Todas las fotos bajaron.')

if __name__ == '__main__':
    main()
