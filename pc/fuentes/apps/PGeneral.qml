import QtQuick
import QtQuick.Layouts
// Lo de toda la PC, junto en un solo lugar. Cada renglon abre su pagina.
Hoja {
    izquierda: [ Tarjeta { Va { va: "acerca"; linea: false } Va { va: "actualizar" } Va { va: "espacio" } } ]
    derecha: [ Tarjeta { Va { va: "fecha"; linea: false } Va { va: "impresoras" } Va { va: "windows" } Va { va: "nube" } } ]
}
