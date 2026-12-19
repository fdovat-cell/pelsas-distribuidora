#!/usr/bin/env python3
# Busca en Supabase la foto de los articulos de Basicos que no tienen foto registrada (sin img ni foto).
# Si la foto existe (fotos-productos/ART.webp), la registra en el articulo (campo img) dentro de data.json.
# No toca nada mas del data.json. Despues de correr esto, correr fotos_basicos_ipad.py para los JPG del iPad.
# Correr desde la carpeta del repo pelsas-distribuidora (donde esta data.json):
#   python3 fotos_basicos_buscar.py
import json, urllib.request, urllib.error

DATA = 'data.json'
BASE = 'https://xxlgsipmocwizhafinwr.supabase.co/storage/v1/object/public/fotos-productos/'


def existe(url):
    req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except urllib.error.HTTPError:
        return False


def main():
    d = json.load(open(DATA, encoding='utf-8'))
    hallados = faltan = 0
    for bid, lista in d['products'].items():
        for p in lista:
            if p.get('activo') is False or not p.get('art') or p.get('img') or p.get('foto'):
                continue
            va = bid == 'basicos' or any(x.get('b') == 'basicos' for x in (p.get('extra') or []))
            if not va or not p.get('v2'):
                continue
            # igual que las demas: la barra del art pasa a guion
            url = BASE + str(p['art']).replace('/', '-') + '.webp'
            if existe(url):
                p['img'] = url
                hallados += 1
                print('HALLADA   ', p['art'], p['name'][:50])
            else:
                faltan += 1
                print('NO ESTA   ', p['art'], p['name'][:50])
    if hallados:
        out = json.dumps(d, ensure_ascii=False, indent=2)
        open(DATA, 'w', encoding='utf-8', newline='').write(out)
    print()
    print('Encontradas y registradas: %d | no estan en Supabase: %d' % (hallados, faltan))
    if hallados:
        print('data.json actualizado: revisar en GitHub Desktop, commit y push.')


if __name__ == '__main__':
    main()
