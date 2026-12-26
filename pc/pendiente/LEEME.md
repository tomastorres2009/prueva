# Escritorio remoto, para la 0.19

`remoto.py` prende krdp, abre el cortafuegos solo para la casa, da una clave nueva y avisa en la isla quién entra. Todo eso está probado.
Falta lo principal: quien entra ve la ventana negra. Por `--plasma` la captura no se activa y por el portal la sesión arranca, pero no llega video.
La prueba es `pruebas/remoto.py`. La página de Ajustes, la orden `onda remoto` y la voz están en el historial (commit f78c3c4).

Lo que ya se sabe (pruebas/video.py): la captura de KWin existe pero queda suspendida, y krdpserver nunca se conecta a ella como consumidor. No es el codificador (libx264 está). Seguir por `setActive` en `AbstractSession.cpp`: puede que el permiso para mandar video llegue antes de que la sesión empiece.
