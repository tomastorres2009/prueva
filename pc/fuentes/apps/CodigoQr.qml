import QtQuick
// Codigo QR a partir de renglones de unos y ceros, con su margen blanco para que cualquier camara lo lea.
Rectangle { id: q; property var filas: []; property string dice: "Código QR"
    implicitWidth: 172; implicitHeight: 172; radius: 14; color: "#ffffff"; Accessible.role: Accessible.Graphic; Accessible.name: dice; onFilasChanged: c.requestPaint()
    Canvas { id: c; anchors.fill: parent; anchors.margins: 13
        onPaint: { const m = q.filas, g = getContext("2d"); g.reset(); if (!m || !m.length) return; const k = Math.floor(width / m.length), o = Math.floor((width - k * m.length) / 2); g.fillStyle = "#1b1030"; for (let y = 0; y < m.length; y++) for (let x = 0; x < m.length; x++) if (m[y][x] === "1") g.fillRect(o + x * k, o + y * k, k, k) } }
}
