import QtQuick
// Pedir un archivo o una carpeta, con la ventana de Onda (onda-elegir). Se usa igual que el FileDialog de Qt.
QtObject { id: s
    property string title; property string modo: "abrir"; property bool varios: false; property var nameFilters: []; property string defaultSuffix; property string nombre; property string carpeta
    property url selectedFile; property var selectedFiles: []; property url selectedFolder; property bool abierto: false
    signal accepted(); signal rejected()
    function open() { if (abierto) return; abierto = true
        const f = nameFilters.map(x => { const m = x.match(/^(.*?)\s*\((.*)\)$/); return { dice: m ? m[1] : x, tipos: (m ? m[2] : x).split(/\s+/) } }); if (f.length && modo === "abrir") f.push({ dice: "Todos los archivos", tipos: ["*"] })
        sis.ejecuta(["/usr/bin/onda-elegir", JSON.stringify({ modo: modo, varios: varios, titulo: title, filtros: f, sufijo: defaultSuffix, nombre: nombre, carpeta: carpeta, recuerda: (modo + title).replace(/[^\w]/g, "") })], t => { abierto = false; let r = {}; try { r = JSON.parse(t.split("\n").pop()) } catch (e) { }
            if (!r.rutas || !r.rutas.length) return rejected(); selectedFiles = r.rutas.map(x => sis.direccion(x)); selectedFile = selectedFiles[0]; selectedFolder = selectedFiles[0]; accepted() }) }
}
