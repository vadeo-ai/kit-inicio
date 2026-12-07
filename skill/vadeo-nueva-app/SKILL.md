---
name: vadeo-nueva-app
description: Arranca un prototipo nuevo con la plantilla de app de Vadeo (React + Hono + Drizzle, corre local sin AWS). Usar cuando la persona quiere crear una app, prototipo o herramienta interna nueva "para llevar a Vadeo", o pide "la plantilla de Vadeo".
---

# Nueva app con la plantilla Vadeo

Hablale a la persona en lenguaje de negocio, sin jerga. Son pocos pasos; no te saltes el 1.

## 1. Preguntar qué quiere hacer (una sola ronda, máx. 4 preguntas)
1. ¿Qué problema resuelve la app y para quién? (una frase)
2. ¿Cómo sabrás que funcionó? (objetivo medible: "pasar de 2 días a 2 horas", "cero errores de digitación")
3. ¿Qué se parece más? **a)** formularios y listas (registrar, aprobar, consultar) · **b)** tablero con cifras y gráficos · **c)** un asistente que lee documentos o responde preguntas · **d)** otra cosa
4. Nombre corto de la app (minúsculas, sin tildes, p. ej. `viaticos`).

> **Servicios del catálogo (HUECO, aún no existe):** aquí la skill mostrará los servicios que el cliente ya tiene activos en Vadeo (identidad, API de datos, conectores) para conectarlos en vez de construirlos. Hoy no hay catálogo: no ofrezcas ninguno ni inventes nombres; si la persona menciona datos de otro sistema, anotalo en `NOTAS-VADEO.md` como "dato externo: <cuál>".

## 2. Bajar la plantilla
Requisitos: Node 22+ y git. Si `gh` está autenticado con acceso a la plantilla:
```bash
gh repo create <nombre> --private --template vadeo-ai/kit-inicio --clone && cd <nombre>
```
Si no hay `gh` o no tiene acceso a esa org (lo normal fuera de Vadeo), usá la copia que te entregó Vadeo:
```bash
npx degit vadeo-ai/kit-inicio <nombre>   # o descomprimí el .zip entregado
cd <nombre> && git init -b main
```
Luego: `npm install` y cambiá `"name"` en `package.json` por `<nombre>`.

## 3. Aplicar la guía de stack (obligatorio, D-384)
La guía está en `docs/guia-stack-prototipar.md` y queda en el repo del prototipo. Al iniciar:
1. **Instrucción base:** la regla de la guía (punto 2) ya manda en este proyecto: React + TS estricto + Tailwind + shadcn, Zod, lógica en una función por acción del negocio (nunca en componentes), Postgres con llaves foráneas en migraciones SQL, sin claves en el código.
2. **Qué evitar:** lógica solo en el navegador, server actions/SSR, claves pegadas en código o chat, Python para la app principal.
3. **README de roles:** agregá al `README.md` la sección `## Roles` con una tabla `rol · qué ve · qué puede cambiar` (preguntá los roles si no salieron en el paso 1; por rol, sin nombres).
4. **Migraciones:** toda tabla nueva va en `db/migraciones/NNNN_<nombre>.sql`, nunca creada a mano.
5. **Datos de muestra con salida esperada:** por cada acción del negocio, al menos un caso en `pruebas/oro/<entidad>.json` con entrada y resultado esperado. Sin esto no arranca el alistamiento (D-128).
6. **Bitácora:** agregá al final de `docs/decisiones.md` la entrada `#002 · negocio · N0` con el objetivo medible de la pregunta 2 (por rol, sin nombres). Hacé el primer commit.

Si la persona ya trae un prototipo de Lovable, v0, Bolt o Supabase, seguí los puntos 6, 7 y 8 de la guía en vez de empezar de cero. Si el prototipo usa RLS, la receta RLS → código del punto 8 es obligatoria (prueba por política + barrido de rutas).

## 4. Explicar cómo arrancar (decíselo así)
- "Escribí `npm run dev` y abrí http://localhost:5173. Ya hay un ejemplo de **tareas** que funciona: crear, cambiar estado y borrar."
- "Los datos quedan en tu computador (carpeta `.datos/`); no hace falta AWS, Docker ni claves. El login es de mentira (usuario `demo`) y Vadeo lo cambia por el real."
- "Pedime lo que necesitás en tus palabras; yo copio el patrón del ejemplo."

## 5. Según el tipo (pregunta 3)
- **a) formularios:** reemplazá `tareas` por la entidad real siguiendo `CLAUDE.md` regla 2 (esquema Zod → tabla + migración → carpeta en `api/funciones/` con rutas y `funcion.yaml` → pantalla → caso de oro).
- **b) tablero:** agregá `recharts`; las consultas son de solo lectura. Si los datos vienen de otro sistema, usá datos de muestra en `pruebas/` y anotalo en `NOTAS-VADEO.md`.
- **c) asistente/IA:** dejá el ejemplo y anotá en `NOTAS-VADEO.md` "variante agente". La función agente todavía no está en la plantilla: un solo punto de entrada al modelo (`llamarModelo()` en `llm.ts`), prompts en archivos `.md`. **En local y en preview/dev el modo por defecto es `LLM_MODO=puente`** (puente IA por suscripción de Vadeo: cola SQS `puente-ia-pedidos` en vadeo-dev → `claude -p`); sin llaves de API. Candados del puente: solo dev/preview, solo usuarios @sugarvalley.co, 5000 llamadas/día y 1000 por usuario; **nunca prod ni clientes** (en prod va la pasarela de modelos de Vadeo). Sin puente disponible, respuesta simulada. Si hace falta buscar en documentos, no uses servicios de embeddings en la nube: seguí "Búsqueda en documentos" del README (modelo local pequeño) y anotalo en `NOTAS-VADEO.md`.
- **d) otra:** seguí la regla 10 de `CLAUDE.md`.

Desde aquí manda `CLAUDE.md` del proyecto, con la guía de stack como referencia. Antes de cada entrega: `npm run verificar` y revisar que README de roles, migraciones, casos de oro y bitácora estén al día (guía, punto 4).
