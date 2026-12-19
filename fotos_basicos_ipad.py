#!/usr/bin/env python3
# Fotos para el iPad de los articulos que estan en Basicos pero vienen de otras marcas (papeleria).
# Correr desde la carpeta del repo pelsas-distribuidora (donde estan data.json y img-ipad/).
#   python3 fotos_basicos_ipad.py            -> baja solo las que faltan
#   python3 fotos_basicos_ipad.py --force    -> vuelve a bajar todas (pisa las JPG existentes)
# Necesita Pillow (pip install pillow).
import io, json, os, re, sys, urllib.request
from PIL import Image

DATA = 'data.json'
OUT = os.path.join('img-ipad', 'p')
FOTO_SITE = 'https://pelsas-papeleria.pages.dev/'
LADO = 500        # lado mayor en px
CALIDAD = 85
FORCE = '--force' in sys.argv


def seguro(a):
    # igual que ipad.html: todo lo que no sea letra, numero, _ . - pasa a _
    return re.sub(r'[^A-Za-z0-9_.-]', '_', str(a))


def bajar(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return Image.open(io.BytesIO(r.read()))


def recorte(pagina, f):
    # f = {p, x, y, w, h}: x,y,w,h en % del ancho/alto de la pagina del catalogo
    W, H = pagina.size
    box = (round(f['x'] / 100 * W), round(f['y'] / 100 * H),
           round((f['x'] + f['w']) / 100 * W), round((f['y'] + f['h']) / 100 * H))
    return pagina.crop(box)


def a_jpg(im, destino):
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        fondo = Image.new('RGB', im.size, (255, 255, 255))
        fondo.paste(im, mask=im.split()[-1])
        im = fondo
    else:
        im = im.convert('RGB')
    im.thumbnail((LADO, LADO), Image.LANCZOS)
    im.save(destino, 'JPEG', quality=CALIDAD, optimize=True)


def articulos_basicos(d):
    # los propios de basicos + los de otras marcas con extra -> basicos
    vistos = {}
    for bid, lista in d['products'].items():
        for p in lista:
            if p.get('activo') is False or not p.get('art'):
                continue
            va = bid == 'basicos' or any(x.get('b') == 'basicos' for x in (p.get('extra') or []))
            if va:
                vistos[str(p['art'])] = p
    return vistos


def main():
    d = json.load(open(DATA, encoding='utf-8'))
    os.makedirs(OUT, exist_ok=True)
    ok = salt = sinfoto = 0
    fallas = []
    paginas = {}
    for art, p in sorted(articulos_basicos(d).items()):
        destino = os.path.join(OUT, seguro(art) + '.jpg')
        if os.path.exists(destino) and not FORCE:
            salt += 1
            continue
        f = p.get('foto')
        try:
            if p.get('img'):
                im = bajar(p['img'])
            elif f and f.get('p') and f.get('w', 0) > 0 and f.get('h', 0) > 0:
                if f['p'] not in paginas:
                    paginas[f['p']] = bajar(FOTO_SITE + f['p'])
                im = recorte(paginas[f['p']], f)
            else:
                sinfoto += 1
                print('SIN FOTO  ', art, p.get('name', ''))
                continue
            a_jpg(im, destino)
            ok += 1
            print('OK        ', art)
        except Exception as e:
            fallas.append(art)
            print('FALLO     ', art, e)
    print()
    print('Listas: %d | ya estaban: %d | sin foto: %d | fallaron: %d' % (ok, salt, sinfoto, len(fallas)))
    if fallas:
        print('Fallaron:', ', '.join(fallas))


if __name__ == '__main__':
    main()
