#!/usr/bin/env python3
"""Lista_Precios_Funda.xlsx -> lista.json (lo corre GitHub solo)."""
import json, re, datetime, openpyxl

def txt(v):
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return re.sub(r'\s+', ' ', re.sub(r'\*+', ' ', str(v if v is not None else ''))).strip()

wb = openpyxl.load_workbook('Lista_Precios_Funda.xlsx', read_only=True, data_only=True)
ws = wb['Lista'] if 'Lista' in wb.sheetnames else wb.worksheets[0]
rows = ws.iter_rows(values_only=True)
cab = [txt(c).lower().replace('ó', 'o') for c in next(rows)]
i, j, k = (cab.index(n) for n in ('codigo', 'producto', 'precio'))  # si faltan, falla y queda la lista anterior

items, avisos, vistos, rubro, sub = [], [], set(), 'Otros', 'Otros'
for n, r in enumerate(rows, 2):
    r = list(r) + [None] * 3
    cod, nom, precio = txt(r[i]), txt(r[j]), r[k]
    if not cod and not nom: continue
    if not nom and precio in (None, ''):  # fila de rubro
        a, _, b = cod.partition(' - ')
        rubro = re.sub(r'^\d+\s+|\s*-\s*$', '', a).strip()
        sub = re.sub(r'^\d+\w*\s+', '', b).strip() or 'Varios'
        continue
    try:
        precio = round(float(str(precio).replace(',', '.')), 2)
        assert precio > 0 and cod and nom
    except Exception:
        avisos.append(f'Fila {n}: sin precio o datos incompletos: {cod} {nom}'); continue
    if cod in vistos:
        avisos.append(f'Fila {n}: código repetido: {cod} {nom}'); continue
    vistos.add(cod)
    items.append([cod, nom, precio, rubro, sub])
if not items: raise SystemExit('No hay productos: se mantiene la lista anterior.')

sin = []  # hoja opcional "Sinonimos": dos columnas (lo que escribís, lo que busca)
if 'Sinonimos' in wb.sheetnames:
    sin = [[txt(r[0]), txt(r[1])] for r in wb['Sinonimos'].iter_rows(values_only=True) if len(r) > 1 and r[0] and r[1]]
hoy = datetime.datetime.utcnow() - datetime.timedelta(hours=3)
json.dump({'fecha': hoy.strftime('%d/%m/%Y %H:%M'), 'sin': sin, 'items': items},
          open('lista.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
open('lista_avisos.txt', 'w', encoding='utf-8').write('\n'.join(avisos) or 'Sin avisos.')
print(len(items), 'productos,', len(avisos), 'avisos')
