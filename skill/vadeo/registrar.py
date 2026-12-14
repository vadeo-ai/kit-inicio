#!/usr/bin/env python3
"""Sube la app al catálogo de Vadeo en estado «Cargada» con su talla (E4, solo dev).

Uso: registrar.py --nombre "<nombre de la app>" [--descripcion "..."] [--area "..."] [--talla .vadeo/talla.json]
Necesita VADEO_CONSOLA_URL (p. ej. la de dev) y VADEO_REGISTRO_TOKEN (token de servicio que entrega Vadeo; nunca se imprime).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

p = argparse.ArgumentParser()
p.add_argument("--nombre", required=True)
p.add_argument("--descripcion", default="")
p.add_argument("--area")
p.add_argument("--tipo", default="administrativa")
p.add_argument("--talla", default=".vadeo/talla.json")
a = p.parse_args()

url, token = os.environ.get("VADEO_CONSOLA_URL"), os.environ.get("VADEO_REGISTRO_TOKEN")
if not url or not token:
    sys.exit("Falta VADEO_CONSOLA_URL o VADEO_REGISTRO_TOKEN: pedíselos a Vadeo. Nada se subió.")
talla = json.load(open(a.talla, encoding="utf-8"))
cuerpo = {"nombre": a.nombre, "descripcion": a.descripcion, "tipo": a.tipo, "talla": talla}
if a.area:
    cuerpo["area"] = a.area
req = urllib.request.Request(url.rstrip("/") + "/api/registro/apps", data=json.dumps(cuerpo).encode(), method="POST",
                             headers={"content-type": "application/json", "authorization": f"Bearer {token}"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        b = json.load(r)
        print(f'{"Registrada" if b["nuevo"] else "Actualizada"}: «{a.nombre}» en estado {b["estado"]}, talla {b["talla"]} ({b["totalServicios"]} servicio/s). id {b["id"]}')
except urllib.error.HTTPError as e:
    sys.exit(f"No se pudo registrar ({e.code}): {e.read().decode(errors='ignore')[:300]}")
