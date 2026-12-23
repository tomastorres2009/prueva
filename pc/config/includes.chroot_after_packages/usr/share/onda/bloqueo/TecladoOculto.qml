// Reserva el teclado en pantalla para que Qt no abra el suyo encima del bloqueo.
import QtQuick
import QtQuick.VirtualKeyboard
InputPanel { visible: false }
