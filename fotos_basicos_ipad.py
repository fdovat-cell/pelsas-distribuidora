#!/usr/bin/env python3
"""
Genera los JPG que usa el iPad (img-ipad/p/<codigo>.jpg) a partir de data.json.

- Artículos con foto del catálogo de marcas (campo "foto": página + zona): baja la
  página de pelsas-papeleria y recorta la zona del artículo.
- Artículos con foto en Supabase (campo "img"): la baja y la pasa a JPG.

Nunca pisa un JPG que ya existe: solo crea los que faltan.
Si un archivo falla se avisa y se sigue con el resto; la próxima corrida lo reintenta.

Uso (desde la carpeta del repo):
    python3 fotos_basicos_ipad.py
Necesita Pillow:  sudo apt install python3-pil   (en GitHub Actions se instala solo)
"""
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

from PIL import Image

DATA = Path("data.json")
SALIDA = Path("img-ipad/p")
MAX_LADO = 900          # px del lado más largo
CALIDAD = 85
FUENTES_PAGINAS = [
    "https://raw.githubusercontent.com/fdovat-cell/pelsas-papeleria/main/",
    "https://pelsas-papeleria.pages.dev/",
]
UA = {"User-Agent": "Mozilla/5.0"}


def seguro(art):
    """Mismo nombre que arma ipad.html (función seguro)."""
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(art))


def bajar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


_paginas = {}
def pagina(ruta):
    if ruta in _paginas:
        return _paginas[ruta]
    ultimo = None
    for base in FUENTES_PAGINAS:
        try:
            img = Image.open(io.BytesIO(bajar(base + ruta)))
            img.load()
            _paginas[ruta] = img
            return img
        except Exception as e:
            ultimo = e
    raise RuntimeError(f"no pude bajar la página {ruta}: {ultimo}")


def a_rgb(img):
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGBA")
        fondo = Image.new("RGB", img.size, (255, 255, 255))
        fondo.paste(img, mask=img.split()[-1])
        return fondo
    return img.convert("RGB")


def guardar(img, destino):
    img = a_rgb(img)
    if max(img.size) > MAX_LADO:
        img.thumbnail((MAX_LADO, MAX_LADO), Image.LANCZOS)
    img.save(destino, "JPEG", quality=CALIDAD, optimize=True)


def recortar(foto):
    pg = pagina(foto["p"])
    W, H = pg.size
    x0 = foto["x"] / 100 * W
    y0 = foto["y"] / 100 * H
    x1 = (foto["x"] + foto["w"]) / 100 * W
    y1 = (foto["y"] + foto["h"]) / 100 * H
    return pg.crop((round(x0), round(y0), round(x1), round(y1)))


def main():
    if not DATA.exists():
        sys.exit("No encuentro data.json: corré el script desde la carpeta del repo.")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    SALIDA.mkdir(parents=True, exist_ok=True)

    pendientes, vistos = [], set()
    for arr in data.get("products", {}).values():
        for p in arr:
            art = str(p.get("art") or "").strip()
            if not art or p.get("activo") is False:
                continue
            if not (p.get("foto") or p.get("img")):
                continue
            nombre = seguro(art)
            if nombre in vistos or (SALIDA / f"{nombre}.jpg").exists():
                continue
            vistos.add(nombre)
            pendientes.append((art, nombre, p))

    print(f"JPG a crear: {len(pendientes)}", flush=True)
    ok, fallos = 0, []
    for art, nombre, p in pendientes:
        destino = SALIDA / f"{nombre}.jpg"
        try:
            if p.get("foto"):
                img = recortar(p["foto"])
            else:
                img = Image.open(io.BytesIO(bajar(p["img"])))
                img.load()
            guardar(img, destino)
            ok += 1
            print(f"OK    {art} -> {destino}", flush=True)
        except Exception as e:
            fallos.append(art)
            print(f"ERROR {art}: {e}", flush=True)
            if destino.exists():
                destino.unlink()

    print(f"\nCreados: {ok} | con error: {len(fallos)}")
    if fallos:
        print("Con error (se reintentan en la próxima corrida):", " ".join(fallos))


if __name__ == "__main__":
    main()
