# Conectar la cuenta de Frecuencia

Todo lo de la PC está hecho. Para enchufarla faltan cuatro pasos, y tres son del servidor (con permiso de Tomás):

1. Revisar y correr `frecuencia.sql`: dos tablas nuevas y una función. No cambia nada de lo que ya hay.
2. Publicar una función de borde `onda_entra` que reciba `{quien, clave}` (usuario o número de 9 cifras), busque el correo y devuelva la sesión.
   Debe usar los mismos límites de intentos y suspensiones que ya tiene la app, y contestar igual si el usuario no existe que si la clave está mal.
3. En `/etc/onda/cuenta.json` poner `servidor`, `clave_publica` (la publicable, nunca la de servicio) y `"conectada": true`.
4. Correr `python3 pc/conectar/prueba.py`: hace el recorrido completo contra un servidor de mentira.

Qué viaja: colores, forma de la barra, isla y nombres de apps. Nunca archivos, fotos ni claves. La sesión queda en el llavero del sistema.

Para más adelante, cada una con su propio conector: chats abiertos solos, desbloquear con el celular, encontrar o bloquear la PC a distancia,
recuperar la PC con la cuenta, claves del wifi (tendrían que ir cifradas de punta a punta).
