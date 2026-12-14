#!/usr/bin/env python3
"""Inventario determinista de operaciones de una app (paso 1 y 2 del modelo de sizing).

Uso: inventario.py <carpeta-app> [-o inventario.json]

Encuentra rutas de API (Next.js app/pages, Hono/Express/Fastify) y archivos con
server actions, y marca cada operación como: cuenta · plataforma · basico · salida.
No agrupa en servicios: eso lo hace la persona/agente (contar.md) y lo cierra tallar.py.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TALLAS = json.load(open(os.path.join(AQUI, "tallas.json"), encoding="utf-8"))
NO_CUENTAN = TALLAS["no_cuentan"]

IGNORAR_DIRS = {"node_modules", ".git", ".next", "dist", "build", "coverage", ".turbo", ".vercel",
                "e2e", "pruebas", "tests", "__tests__", "test", "respaldos", ".datos"}
EXT = (".js", ".ts", ".mjs", ".jsx", ".tsx")
METODOS = ("GET", "POST", "PUT", "PATCH", "DELETE")
RE_NEXT_EXPORT = re.compile(r"export\s+(?:async\s+)?(?:function|const)\s+(GET|POST|PUT|PATCH|DELETE)\b")
RE_ROUTER = re.compile(r"""\.(get|post|put|patch|delete)\(\s*["'`](/[^"'`]*)["'`]""", re.I)
RE_USE_SERVER = re.compile(r"""^\s*["']use server["']""", re.M)
RE_ACTION = re.compile(r"export\s+async\s+function\s+(\w+)")


def ruta_next(rel):
    partes = rel.replace(os.sep, "/").split("/")
    if "app" in partes:
        i = len(partes) - 1 - partes[::-1].index("app")
        partes = partes[i + 1:-1]
    elif "pages" in partes:
        i = partes.index("pages")
        partes = partes[i + 1:]
        partes[-1] = re.sub(r"\.(js|ts|mjs|jsx|tsx)$", "", partes[-1])
        if partes[-1] == "index":
            partes = partes[:-1]
    partes = [p for p in partes if not (p.startswith("(") and p.endswith(")"))]
    return "/" + "/".join(partes)


def segmentos(ruta):
    return [s for s in ruta.strip("/").split("/") if s and not s.startswith(("[", ":", "{"))]


def dominio(ruta):
    seg = [s for s in segmentos(ruta) if s not in ("api", "v1", "v2")]
    return seg[0] if seg else "(raiz)"


def clasificar(metodo, ruta):
    seg = segmentos(ruta)
    for s in seg:
        if s in NO_CUENTAN["plataforma"]:
            return "plataforma", f"plataforma ({s})"
    for s in seg:
        if s in NO_CUENTAN["basicos"]:
            return "basico", f"básico de plataforma ({s}, D-275)"
    if metodo == "GET":
        return "salida", "solo lectura (D-331)"
    return "cuenta", ""


def recorrer(raiz):
    for d, dirs, archivos in os.walk(raiz):
        dirs[:] = [x for x in dirs if x not in IGNORAR_DIRS and not x.startswith(".")]
        for a in archivos:
            if a.endswith(EXT) and not re.search(r"\.(test|spec)\.", a):
                yield os.path.join(d, a)


def inventariar(raiz):
    ops, acciones, vistos = [], [], set()
    for ruta_abs in recorrer(raiz):
        rel = os.path.relpath(ruta_abs, raiz)
        try:
            txt = open(ruta_abs, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        base = os.path.basename(rel)
        encontrados = []
        es_next = re.match(r"route\.(js|ts|mjs)$", base) or ("/pages/api/" in "/" + rel.replace(os.sep, "/"))
        if es_next:
            r = ruta_next(rel)
            metodos = RE_NEXT_EXPORT.findall(txt)
            if not metodos and "/pages/api/" in "/" + rel.replace(os.sep, "/"):
                metodos = [m for m in METODOS if re.search(rf"""method\s*===?\s*["']{m}["']""", txt)] or ["POST"]
            encontrados = [(m, r) for m in metodos]
        else:
            encontrados = [(m.upper(), r) for m, r in RE_ROUTER.findall(txt)]
            if encontrados:
                # Hono/Express montan prefijos: se anota el archivo para que el agente los junte.
                pref = os.path.basename(os.path.dirname(rel))
                encontrados = [(m, r if r.startswith("/api") else f"/api/{pref}{r if r != '/' else ''}") for m, r in encontrados]
        for m, r in encontrados:
            clave = (m, r)
            if clave in vistos:
                continue
            vistos.add(clave)
            clase, motivo = clasificar(m, r)
            ops.append({"metodo": m, "ruta": r, "archivo": rel, "clase": clase, "motivo": motivo, "dominio": dominio(r)})
        if RE_USE_SERVER.search(txt):
            for f in RE_ACTION.findall(txt):
                acciones.append({"accion": f, "archivo": rel})
    ops.sort(key=lambda o: (o["ruta"], o["metodo"]))
    cuentan = [o for o in ops if o["clase"] == "cuenta"]
    por_dom = {}
    for o in cuentan:
        por_dom.setdefault(o["dominio"], []).append(f'{o["metodo"]} {o["ruta"]}')
    return {
        "app": os.path.basename(os.path.abspath(raiz)),
        "version_modelo": TALLAS["version_modelo"],
        "totales": {c: sum(1 for o in ops if o["clase"] == c) for c in ("cuenta", "plataforma", "basico", "salida")},
        "dominios_sugeridos": por_dom,
        "server_actions": acciones,
        "operaciones": ops,
    }


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    raiz = sys.argv[1]
    salida = sys.argv[sys.argv.index("-o") + 1] if "-o" in sys.argv else None
    inv = inventariar(raiz)
    txt = json.dumps(inv, ensure_ascii=False, indent=2)
    if salida:
        open(salida, "w", encoding="utf-8").write(txt + "\n")
        t = inv["totales"]
        print(f'{inv["app"]}: {t["cuenta"]} operaciones que cuentan · {t["salida"]} salidas · '
              f'{t["plataforma"]} plataforma · {t["basico"]} básicos · {len(inv["dominios_sugeridos"])} dominios sugeridos → {salida}')
    else:
        print(txt)


if __name__ == "__main__":
    main()
