import QtQuick
import QtQuick.Layouts
// Lo de toda la PC, junto en un solo lugar. Cada renglon abre su pagina.
Hoja { id: h
    property var e: ({ pedido: "", antes: "" }); property bool seguro: false
    function pide(q) { seguro = false; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/estreno.py", q], t => { try { h.e = JSON.parse(t) } catch (x) { } }) }
    Component.onCompleted: pide("estado")
    function sale() { sis.abre(["qdbus6", "org.kde.LogoutPrompt", "/LogoutPrompt", "promptLogout"]) }
    izquierda: [ Tarjeta { Va { va: "acerca"; linea: false } Va { va: "actualizar" } Va { va: "espacio" } } ]
    derecha: [ Tarjeta { Va { va: "fecha"; linea: false } Va { va: "impresoras" } Va { va: "windows" } Va { va: "nube" } } ,
        Tarjeta { titulo: "Empezar de nuevo"
            Fila { linea: false; visible: h.e.pedido === ""; dice: "Ajustes como recién instalados"; abajo: h.seguro ? "Tus archivos, apps y cuentas no se tocan" : "Colores, barra, atajos y pantalla"
                Boton { dice: h.seguro ? "Sí, dejarlos nuevos" : "Dejar nuevos"; fuerte: h.seguro; onToque: { if (h.seguro) h.pide("pide"); else h.seguro = true } } }
            Fila { visible: h.e.pedido === "" && h.e.antes !== ""; dice: "Volver a los de antes"; abajo: "Los que tenías se guardaron"; Boton { dice: "Volver"; onToque: h.pide("vuelve") } }
            Fila { linea: false; visible: h.e.pedido !== ""; dice: "Falta cerrar la sesión"; abajo: h.e.pedido === "vuelve" ? "Al entrar vuelven tus ajustes de antes" : "Al entrar quedan como nuevos"; Boton { dice: "Dejarlo así"; onToque: h.pide("nada") } Boton { dice: "Cerrar sesión"; fuerte: true; onToque: h.sale() } } } ]
}
