import QtQuick
Item { id: m; property var hoja; property var equipos: []; property var qr: []
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/celular.py"]
    function une(id) { sis.sigue("uneCel", py.concat(["une", id])) }
    Component.onCompleted: sis.sigue("buscaCel", py.concat(["busca"]))
    Component.onDestruction: { sis.para("buscaCel"); sis.para("uneCel") }
    Connections { target: sis; function onLinea(id, t) { if (id !== "buscaCel" && id !== "uneCel") return; let r; try { r = JSON.parse(t) } catch (e) { return }
        if (r.qr) m.qr = r.qr
        else if (r.equipos) { m.equipos = r.equipos.filter(x => !x.listo).map(x => ({ id: x.id, nombre: x.nombre, modelo: /phone|tablet/.test(x.tipo) ? "celular" : "", glifo: /phone|tablet/.test(x.tipo) ? "celular" : "equipo", tono: /phone|tablet/.test(x.tipo) ? "#d9432f" : "#1787a8" })); if (m.hoja.fase === "busca") m.hoja.nota = r.nota || "" }
        else if (r.fase === "espera") m.hoja.clave = r.clave || ""
        else m.hoja.termina(r.fase === "listo", r.nota || "") } }
}
