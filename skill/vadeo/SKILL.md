---
name: vadeo
description: Skill oficial de Vadeo. `/vadeo tallar` mide la talla de una app (servicios de negocio y talla XS–XL) leyendo su código; `/vadeo registrar` (en desarrollo) la sube al catálogo. Usar cuando piden "tallar", "medir la talla", "cuántos servicios tiene", "registrar la app en Vadeo".
version: 1.0.0-alfa.1
---

# Vadeo

Hablá en lenguaje de negocio. Nunca muestres precios: la talla solo define el setup.

## Subcomandos
| Comando | Qué hace | Estado |
|---|---|---|
| `tallar [carpeta]` | Mide la app: servicios de negocio, operaciones, talla | listo (alfa) |
| `registrar` | Sube la ficha (estado *Cargada*) con su `talla.json` al catálogo | alfa solo dev, ver `registrar.md` |
| `ayuda` | Esta tabla | listo |

## tallar
1. Inventario determinista (no lo hagas a ojo):
   `python3 <esta-skill>/sizing/inventario.py <carpeta-app> -o .vadeo/inventario.json`
2. Leé `sizing/contar.md` y armá `.vadeo/agrupacion.json` agrupando los dominios sugeridos en servicios de negocio
   (permisos primero; 1 operación se une al más cercano; salidas no cuentan). Mirá también `lib/` y páginas de servidor:
   la lógica que guarda o calcula algo que no existe en otra parte va como `"logica"` del servicio.
3. Cerrá la talla:
   `python3 <esta-skill>/sizing/tallar.py .vadeo/inventario.json --agrupacion .vadeo/agrupacion.json --salida .vadeo`
4. Corregí lo que digan los avisos y repetí 3 hasta que no queden operaciones sueltas.
5. Contale a la persona en 3–5 frases: talla, cuántos servicios y cuáles, qué no contó y por qué, si es medido o estimado.
   Los archivos quedan en `.vadeo/talla.json` y `.vadeo/INFORME_TALLA.md`. Nada se sube a ningún lado.

Código incompleto o sin código → `"confianza": "estimado"` y decilo con rango.
