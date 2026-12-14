# Cómo contar servicios (modelo vigente 2026-12-14)

Unidad = **servicio de negocio**: un dominio con nombre propio, sus operaciones, datos y reglas. Se nombra por su alcance
(«Proyección del presupuesto de nómina», no «Nómina»). **Operación** = acción de API (método + ruta) o lógica de servidor/`lib/`
que crea o cambia datos del proceso, o calcula algo que no existe en otra parte.

1. **Inventario**: lo da `inventario.py` (rutas Next.js, Hono/Express, server actions). Revisá también `lib/` y páginas de servidor.
2. **Quitar lo que no cuenta**: plataforma (login/MFA, roles y permisos, parámetros, `/api/ia`, `/api/uso`, salud, front);
   básicos (usuarios, respaldos, auditoría, notificaciones); **salidas** (listar, consultar, exportar, informes, planos que solo leen,
   van dentro del servicio cuyos datos leen); conectores sin reglas propias; número de Lambdas/colas. `inventario.py` marca lo obvio;
   lo demás va en `"excluir": {"dominio": "motivo"}`.
3. **Agrupar** dominios en servicios. **Permisos primero**: lo que usa otro público con su propio acceso (ciudadanos, aliados,
   proveedores) es servicio aparte aunque escriba la misma tabla (`"permisos_propios": true`).
4. **Operaciones por servicio**: 1–14 = 1 · 15–26 = 2 · 27–38 = 3 · +1 cada 12. Con 13–14 solo aviso de diseño.
5. **Desempates**: servicio de 1 operación se une al más cercano salvo permisos/escala/seguridad propios. Variante del mismo
   dominio (otro filtro, otro reporte) = mismo servicio.
6. **Talla**: XS 1 · S 2–3 · M 4–6 · L 7–10 · XL 11+. App local en el computador = XXS. Datos altamente sensibles
   (nómina, salud, biométricos) suben XS → S; dato personal simple no sube (`"datos_sensibles": true`).
7. Servicio compartido con otra app del **mismo cliente** se cobra una vez: anotalo en `"reutiliza"`.
8. App personal (un usuario, sin intención de compartir) → `"personal": true`: va al catálogo, no se talla.
   Código incompleto → `"confianza": "estimado"` y rango.
