#!/usr/bin/env python3
"""Cierra la talla (pasos 3 a 8 del modelo de sizing) → talla.json + INFORME_TALLA.md.

Uso: tallar.py <inventario.json> [--agrupacion agrupacion.json] [--salida carpeta]

agrupacion.json (la arma el agente siguiendo contar.md; sin ella, un servicio por dominio sugerido):
{
  "servicios": [
    {"nombre": "Proyección del presupuesto de personal", "dominios": ["nomina"],
     "logica": ["lib/nomina-motor.js: cálculo de la proyección"], "permisos_propios": false}
  ],
  "excluir": {"nivel1": "estructura de permisos (plataforma)"},
  "datos_sensibles": true, "personal": false, "local": false,
  "reutiliza": ["Consolidado (ya cobrado en app X)"],
  "conectores": ["SIESA (plano, salida)"],
  "confianza": "medido"
}
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TALLAS = json.load(open(os.path.join(AQUI, "tallas.json"), encoding="utf-8"))


def servicios_por_operaciones(n):
    tope, paso = TALLAS["operaciones_por_servicio"]["tope"], TALLAS["operaciones_por_servicio"]["paso"]
    return 1 if n <= tope else 1 + math.ceil((n - tope) / paso)


def talla_de(total):
    for e in TALLAS["escalera"]:
        if total >= e["min"] and (e["max"] is None or total <= e["max"]):
            return e["talla"]
    return None


def tallar(inv, agr):
    excluir = agr.get("excluir", {})
    cuentan = [o for o in inv["operaciones"] if o["clase"] == "cuenta"]
    excluidas = [{"op": f'{o["metodo"]} {o["ruta"]}', "motivo": o["motivo"]} for o in inv["operaciones"] if o["clase"] != "cuenta"]
    grupos = agr.get("servicios") or [{"nombre": d, "dominios": [d]} for d in inv["dominios_sugeridos"]]
    asignado, servicios, avisos = set(), [], []
    for g in grupos:
        ops = [f'{o["metodo"]} {o["ruta"]}' for o in cuentan if o["dominio"] in g.get("dominios", [])]
        asignado.update(ops)
        ops += [f"lógica: {l}" for l in g.get("logica", [])]
        n = len(ops)
        servicios.append({"nombre": g["nombre"], "operaciones": ops, "n": n,
                          "equivale": servicios_por_operaciones(n) if n else 0,
                          "permisos_propios": bool(g.get("permisos_propios"))})
        if n in TALLAS["operaciones_por_servicio"]["aviso_diseno"]:
            avisos.append(f'«{g["nombre"]}» tiene {n} operaciones: aviso de diseño (D-331), sin cobro extra.')
        if n == 1 and not g.get("permisos_propios"):
            avisos.append(f'«{g["nombre"]}» tiene 1 operación: se une al servicio más cercano salvo permisos/escala/seguridad propios (D-333).')
        if n == 0:
            avisos.append(f'«{g["nombre"]}» quedó sin operaciones: revisar la agrupación.')
    for o in cuentan:
        k = f'{o["metodo"]} {o["ruta"]}'
        if k in asignado:
            continue
        if o["dominio"] in excluir:
            excluidas.append({"op": k, "motivo": excluir[o["dominio"]]})
        else:
            avisos.append(f"{k} no quedó en ningún servicio ni excluida: asignarla.")
    total = sum(s["equivale"] for s in servicios)
    if agr.get("personal"):
        talla, total = "catálogo directo (personal, D-330)", 0
    elif agr.get("local"):
        talla = "XXS"
    else:
        talla = talla_de(total) if total else "sin servicios"
    sube = bool(agr.get("datos_sensibles")) and talla == "XS"
    return {
        "app": agr.get("app", inv["app"]),
        "servicios": servicios,
        "total_servicios": total,
        "talla_base": talla,
        "sube_por_sensibles": sube,
        "talla": "S" if sube else talla,
        "excluidas": excluidas,
        "conectores": agr.get("conectores", []),
        "reutiliza": agr.get("reutiliza", []),
        "confianza": agr.get("confianza", "estimado"),
        "avisos": avisos,
        "version_modelo": TALLAS["version_modelo"],
    }


def informe(t):
    l = [f'# Talla de «{t["app"]}»', "",
         f'**Talla: {t["talla"]}** · {t["total_servicios"]} servicio(s) de negocio · confianza: **{t["confianza"]}**'
         + (" · sube de XS a S por datos altamente sensibles (D-279)" if t["sube_por_sensibles"] else ""), "",
         "La talla define solo el setup. Este informe no trae precios.", "", "## Servicios", "",
         "| Servicio | Operaciones | Cuenta como |", "|---|---|---|"]
    for s in t["servicios"]:
        l.append(f'| {s["nombre"]} | {s["n"]} | {s["equivale"]} |')
    l += ["", "## Qué no cuenta y por qué", ""]
    resumen = {}
    for e in t["excluidas"]:
        resumen[e["motivo"] or "otro"] = resumen.get(e["motivo"] or "otro", 0) + 1
    l += [f"- {m}: {n}" for m, n in sorted(resumen.items(), key=lambda x: -x[1])]
    if t["conectores"]:
        l += ["", "## Conectores (no suben la talla, D-276)", ""] + [f"- {c}" for c in t["conectores"]]
    if t["reutiliza"]:
        l += ["", "## Reutiliza servicios del mismo cliente (se cobran una vez, D-328 c)", ""] + [f"- {r}" for r in t["reutiliza"]]
    if t["avisos"]:
        l += ["", "## Avisos", ""] + [f"- {a}" for a in t["avisos"]]
    if t["confianza"] != "medido":
        l += ["", "> Estimado: el número firme sale del recuento con el código completo antes del paso a producción (D-334)."]
    l += ["", "## Detalle por servicio", ""]
    for s in t["servicios"]:
        l += [f'### {s["nombre"]}', ""] + [f"- `{o}`" for o in s["operaciones"]] + [""]
    return "\n".join(l)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    a = sys.argv
    inv = json.load(open(a[1], encoding="utf-8"))
    agr = json.load(open(a[a.index("--agrupacion") + 1], encoding="utf-8")) if "--agrupacion" in a else {}
    dest = a[a.index("--salida") + 1] if "--salida" in a else "."
    os.makedirs(dest, exist_ok=True)
    t = tallar(inv, agr)
    open(os.path.join(dest, "talla.json"), "w", encoding="utf-8").write(json.dumps(t, ensure_ascii=False, indent=2) + "\n")
    open(os.path.join(dest, "INFORME_TALLA.md"), "w", encoding="utf-8").write(informe(t) + "\n")
    print(f'{t["app"]}: {t["total_servicios"]} servicio(s) → talla {t["talla"]} ({t["confianza"]}); {len(t["avisos"])} aviso(s) → {dest}')


if __name__ == "__main__":
    main()
