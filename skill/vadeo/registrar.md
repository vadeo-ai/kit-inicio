# /vadeo registrar (alfa, solo dev)

Sube la ficha mínima de la app al catálogo de Vadeo en estado **Cargada**, con su `talla.json`.

1. Si no hay `.vadeo/talla.json`, corré antes `tallar`.
2. Preguntá el nombre de la app (3–80 caracteres) y una frase de qué hace.
3. `python3 <esta-skill>/registrar.py --nombre "<nombre>" --descripcion "<frase>"`
   Requiere `VADEO_CONSOLA_URL` y `VADEO_REGISTRO_TOKEN` en el entorno (los entrega Vadeo; nunca los pegues en el chat ni en el código).
4. Contale a la persona: quedó registrada (o actualizada), estado Cargada, talla. Registrar otra vez la misma app solo actualiza la talla.

Hoy entra con token de servicio (E4 sin login). Con E3 pasa a pedir el correo y entra con la sesión de su organización.
