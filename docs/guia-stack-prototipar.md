---
title: "Stack sugerido para prototipar"
subtitle: "Cómo armar tu prototipo para que Vadeo lo lleve a producción sin rehacerlo"
kicker: "Guía · Prototipadores · Vibe coding"
tipo: "Guía"
cliente: "Vadeo"
para: "Quien prototipa (áreas de negocio, freelance, equipos del cliente)"
confidencial: "Uso interno y clientes"
version: "v1"
fecha: "2026-12-06"
---

## [Resumen ejecutivo] Usa la herramienta que quieras; pide React + TypeScript + Tailwind + shadcn y deja los datos claros

Lede: Vadeo lleva tu prototipo a producción con un stack fijo (D-354, ratificado por D-383). Mientras más cerca esté tu prototipo de ese stack, menos cuesta el alistamiento. No tienes que saber programar: basta con pedirle bien las cosas a la herramienta.

1. **El front se reutiliza.** Si tu prototipo está en React + TypeScript + Tailwind + shadcn, las pantallas pasan casi tal cual.
2. **El servidor se traduce.** Next.js, TanStack Start, Supabase o Express se aceptan como entrada; Vadeo los traduce a su plantilla (Hono por función en Lambda, Postgres en Aurora DSQL).
3. **Los datos mandan.** Lo que más ahorra es dejar claras las tablas, los roles y unos datos de muestra con el resultado esperado.

Cifra | Texto
---|---
4 | herramientas recomendadas (Lovable, v0, Bolt, Claude Code)
0 | traducción si usas Claude Code con el kit de Vadeo
1 | requisito sin excepción: datos de muestra con salidas esperadas

## 1. [Qué herramienta] Elige según cuánto quieras acercarte a producción

Cuadro: Herramientas de vibe coding y su distancia al stack Vadeo

| Herramienta | Qué genera | Distancia a Vadeo | Cuándo usarla |
|---|---|---|---|
| Claude Code + kit Vadeo | Exactamente el stack Vadeo | Ninguna | Si ya tienes el kit: es el camino más barato |
| Lovable | React + TS + Tailwind + shadcn sobre TanStack Start; datos en Supabase | Media (backend Supabase) | Prototipos completos con login y base de datos |
| Bolt | React + Vite; Node/Express; Supabase | Baja-media | Prototipos rápidos con API sencilla |
| v0 (Vercel) | Next.js + shadcn + Tailwind | Media (rutas y servidor de Next) | Pantallas e interfaces muy pulidas |

Fuente: comparación de herramientas de Vadeo (dic-2026; las herramientas cambian rápido).

Replit también se acepta, pero a veces genera backend en Python: pídele Node/TypeScript.

## 2. [Qué pedirle] Copia este texto al inicio de tu proyecto

Pega esto como primera instrucción (o en las "instrucciones del proyecto"):

> Usa React con TypeScript estricto, Tailwind y componentes shadcn/ui. Valida formularios y datos con Zod. Nada de lógica de negocio dentro de los componentes: ponla en funciones separadas, una por acción del negocio (por ejemplo "crearSolicitud", "aprobarPresupuesto"). Usa Postgres con tablas y llaves foráneas explícitas, en migraciones SQL. No guardes claves ni contraseñas en el código. Escribe en un archivo README qué hace la app, qué roles de usuario tiene y qué puede hacer cada rol.

#### Evita
- Lógica importante solo en el navegador o dentro de componentes de pantalla.
- Server actions de Next.js para reglas de negocio críticas (son difíciles de auditar); si usas v0, pide que la lógica quede en funciones aparte.
- Claves de API pegadas en el código o en el chat de la herramienta.
- Python para la app principal (solo para análisis de datos).

## 3. [Datos] Deja los datos para que Vadeo los porte sin adivinar

1. **Tablas en migraciones.** Que el esquema quede en archivos SQL (en Supabase, la carpeta `supabase/migrations`), no solo creado a mano en el panel.
2. **Roles escritos.** Una tabla simple: rol · qué ve · qué puede cambiar. Vadeo la convierte en reglas de autorización con pruebas.
3. **Datos de muestra con salida esperada.** Unos casos reales o de ejemplo con el resultado que debe dar la app (las "pruebas de oro"). Sin esto no arranca el alistamiento (D-128).
4. **Sin datos sensibles innecesarios.** Si usas datos reales, solo los que hagan falta; Vadeo los clasifica al recibirlos.
5. **Bitácora de decisiones.** Anota en `docs/decisiones.md` las reglas de negocio que decidiste y por qué (D-355).

## 4. [Entrega] Así le pasas el prototipo a Vadeo

1. Exporta o conecta el proyecto a un repositorio (Lovable, Bolt y v0 lo permiten).
2. Incluye el README con roles, los datos de muestra y la bitácora.
3. Vadeo corre el lector de prototipos: detecta la herramienta de origen y estima la distancia al stack (baja, media o alta), que entra en el costo de alistamiento.

## 5. [Excepciones] Next.js y TanStack Start se aceptan como entrada, no como destino

Vadeo en producción no usa render en servidor (SSR): el front va estático y cada función de negocio es una Lambda. Por eso Next.js y TanStack Start se reciben y se traducen. La app de Presupuesto (CCC) en Next.js es una excepción documentada y no sienta precedente (D-383).

## 6. [De Supabase a Vadeo] Casi todos los prototipos traen Supabase: así se traduce cada pieza

Cuadro: Equivalencias de Supabase en la plataforma Vadeo

| En Supabase | En Vadeo | Qué ayuda que dejes listo |
|---|---|---|
| Tablas Postgres | Drizzle sobre Aurora DSQL (con llaves foráneas) | Migraciones SQL en el repo |
| Auth de Supabase | Login de la plantilla Vadeo (Cognito / SSO del cliente) | Lista de roles y qué hace cada uno |
| Políticas RLS | Autorización dentro de cada función, con prueba automática | Explicar en palabras cada política |
| Edge Functions (Deno) | Hono por función en Lambda | Una función por acción del negocio |
| Storage | S3 | Qué archivos se suben y quién los ve |
| Claves y variables | Secretos gestionados por la tubería | No pegarlas nunca en el código |

Fuente: decisión D-383 de Vadeo; la guía técnica completa se valida portando un prototipo Lovable real.

#### Punto de cuidado
Las políticas RLS son seguridad: si tu app depende de ellas, descríbelas en palabras ("un asesor solo ve sus propias solicitudes"). Vadeo las reescribe como reglas por función y exige pruebas automáticas de permisos antes de producción.

## 7. [Si vienes de Lovable, v0, Bolt o Supabase] Qué hacer antes de pasarlo al kit

- **Lovable / Bolt:** conecta el proyecto a GitHub y exporta. Pantallas (`src/components`, shadcn) se copian a `web/src/`. Lo que esté en `supabase/migrations` pasa a `db/migraciones/` (revisa `npm run verificar`: DSQL no admite todo lo de Supabase).
- **v0 / Next.js:** las páginas pasan como componentes React; cada server action o `route.ts` se vuelve una función en `api/funciones/<accion>/`.
- **Supabase Auth y RLS:** no se copian. Escribe los roles en el README y cada política en palabras; Vadeo las vuelve reglas por función con pruebas.
- **Edge Functions (Deno):** una por acción del negocio → una carpeta en `api/funciones/`.
- **Claves:** bórralas del código y del historial; van como `secreto("NOMBRE")`.
- Pídele a Claude Code con el skill `vadeo-nueva-app`: "porta este prototipo de <herramienta> al kit"; usa esta tabla y la del punto 6.
