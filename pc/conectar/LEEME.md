# La cuenta de Frecuencia en Onda (conectada desde la 0.15)

Onda usa lo que Frecuencia ya tenía y agrega solo dos cosas propias.

- **Entrar:** la función `comunidad-entrar` (usuario, número o correo), con su tope de intentos. Nunca devuelve el correo ni dice si una cuenta existe.
- **Equipos:** la tabla `known_devices`. La PC sale en Ajustes, Dispositivos vinculados, Frecuencia manda su aviso de sesión nueva y desde ahí se le puede cerrar la sesión.
- **Propio:** la tabla `onda_ajustes` y la función `onda_perfil`, en `frecuencia.sql` (migración `onda_ajustes_de_la_cuenta`, ya aplicada).

Qué viaja: colores, forma de la barra, isla y nombres de apps. Nunca archivos, fotos ni claves. La sesión queda en el llavero del sistema.
Para apagarla en una PC: `"conectada": false` en `/etc/onda/cuenta.json`. Para probar el conector sin internet: `python3 pc/conectar/prueba.py`.

Para volver atrás en el servidor:

    drop function public.onda_perfil(); drop table public.onda_ajustes; drop function public.tg_onda_ajustes_cambio();
