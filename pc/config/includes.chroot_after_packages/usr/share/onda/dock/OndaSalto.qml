import QtQuick
// Avisa al dock mientras una app esta abriendo.
QtObject { property var dock; property bool va: false; property bool dicho: false
    function pon(si) { if (si !== dicho && dock) { dicho = si; dock.saltos += si ? 1 : -1 } }
    onVaChanged: pon(va && dock && dock.c.ondaRebota && dock.sirve); Component.onDestruction: pon(false) }
