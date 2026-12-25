import QtQuick
// Estudio: concentrarse, memorizar y el horario.
Ventana { id: app
    nombre: "Estudio"; prefijo: "O"; buscador: ""; inicio: "concentra"; width: 980; height: 640
    secciones: [ { id: "concentra", dice: "Concentración", glifo: "reloj", tono: "#c23a58", sub: "", busca: "" }, { id: "tarjetas", dice: "Tarjetas", glifo: "doble", tono: "#7a55c0", sub: "", busca: "" }, { id: "horario", dice: "Horario", glifo: "fecha", tono: "#2f73c4", sub: "", busca: "" }, { id: "pizarra", dice: "Pizarra", glifo: "lapiz", tono: "#1f8a66", sub: "", busca: "" } ]
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/estudio.py"]; property string error: ""
    function manda(a, cb) { sis.ejecuta(py.concat(a), t => { let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { } error = r && r.error || ""; if (cb) cb(r) }) }
}
