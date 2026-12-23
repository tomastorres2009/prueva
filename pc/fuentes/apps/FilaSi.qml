import QtQuick
// Renglon con interruptor ligado a una clave de configuracion (o suelto, usando «puesto» y «cambia»).
Fila {
    id: f
    property string archivo; property string grupo; property string clave; property bool defecto: false
    property var si: true; property var no: false       // valores que se guardan
    property bool puesto: false
    signal cambia(bool si)
    Component.onCompleted: if (archivo) puesto = String(sis.lee(archivo, grupo, clave, defecto ? si : no)) === String(si)
    Interruptor { dice: f.dice; puesto: f.puesto; onToque: v => { if (f.archivo) { f.puesto = v; sis.pon(f.archivo, f.grupo, f.clave, v ? f.si : f.no) } f.cambia(v) } }
}
