import QtQuick
Ventana { id: app; nombre: "Claves"; prefijo: "S"; lado: false; buscador: ""; width: 900; height: 620; readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/claves.py"] 
    signal trae(string f); Connections { target: puerta; function onPide(p) { if (p.endsWith(".csv")) app.trae(p) } } }
