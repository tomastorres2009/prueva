# Widgets en la pantalla de bloqueo de Onda

Cualquier app puede ofrecer hasta 3 widgets. La app manda **datos**; Onda los dibuja. No se acepta código, HTML ni QML,
porque en esa pantalla se escribe la clave.

D-Bus de sesión: `org.onda.Tarjetas`, objeto `/org/onda/Tarjetas`, interfaz `org.onda.Tarjetas`.

| Método o señal | Para qué |
|---|---|
| `Pon(s json) → s json` | Pone o cambia un widget. Contesta `{"estado": "puesto" \| "espera" \| "negado"}` o `{"error": "..."}` |
| `Quita(s id) → s json` | Lo saca. Fuera de Flatpak: `id@app` |
| señal `Toco(s app, s id, s accion)` | Tocaron el widget (`accion` vacía) o un botón |

La primera vez, Onda le pregunta a la persona. Mientras no diga que sí, el estado es `espera`.

```json
{
  "app": "onda-frecuencia",
  "id": "pareja",
  "tam": "grande",
  "foto": "/ruta/foto.jpg",
  "titulo": "Buenos días",
  "texto": "Hoy te veo",
  "pie": "hace 5 min",
  "personas": [{"nombre": "Ana", "foto": ""}, {"nombre": "Luis", "foto": ""}],
  "cuenta": {"dia": "2025-02-14", "dice": "días juntos"},
  "color": "#c23a58",
  "progreso": 40,
  "minutos": 1440,
  "acciones": [
    {"id": "corazon", "dice": "Mandar un corazón", "glifo": "corazon", "bloqueado": true},
    {"id": "responder", "dice": "Responder", "glifo": "mensaje"}
  ]
}
```

- `app`: nombre del archivo `.desktop`, sin la extensión. En Flatpak se ignora: se usa el de la app.
- `tam`: `chica`, `ancha` o `grande`.
- `foto`: ruta o base64 (JPG, PNG o WEBP, hasta 12 MB). Desde Flatpak, solo base64.
- `cuenta`: días desde o hasta una fecha. Avanza solo, aunque la app esté cerrada.
- `minutos`: cuánto dura. Sin eso, queda hasta que la app lo cambie o lo quite.
- `bloqueado: true`: el botón funciona sin desbloquear, si la app está abierta. Sin eso, primero se pide la clave y después se abre la app.
- `glifo`: corazon, mensaje, llamada, si, no, play, pausa, mas, camara, sonrisa.

Para probar: `python3 -I /usr/lib/onda/tarjetas.py pon '{"app": "onda-frecuencia", "id": "pareja", "titulo": "Hola"}'`
