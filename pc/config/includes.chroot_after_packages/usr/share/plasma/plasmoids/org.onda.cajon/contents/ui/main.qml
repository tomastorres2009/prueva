import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.plasma5support as P5

PlasmoidItem {
    id: raiz
    preferredRepresentation: fullRepresentation
    fullRepresentation: compactRepresentation
    toolTipMainText: "Aplicaciones"; toolTipSubText: ""

    property bool abierto: false; property string modo: "inicio"       // «buscar»: lo que sale de la caja Buscar
    property var boton: null
    // Windows + S: lo pide atajos.py, que no puede tocar el boton
    Connections { target: Plasmoid.configuration; function onPideChanged() { if (Plasmoid.configuration.pide > 0) { raiz.modo = "buscar"; raiz.abierto = !raiz.abierto } } }
    P5.DataSource { id: orden; engine: "executable"; onNewData: s => disconnectSource(s) }
    readonly property string forma: Plasmoid.configuration.forma
    property var categorias: []        // [{nombre, modelo}]
    signal reset()                     // lo pide el modelo de Plasma

    Kicker.RootModel {
        id: arbol
        autoPopulate: false; appNameFormat: 0; flat: true; sorted: true; showSeparators: false; appletInterface: raiz
        showAllApps: true; showAllAppsCategorized: false; showTopLevelItems: false; showRecentApps: false; showRecentDocs: false; showPowerSession: false; showFavoritesPlaceholder: false
        onCountChanged: raiz.arma()
        Component.onCompleted: {
            favoritesModel.initForClient("org.onda.cajon.diario")
            if (!Plasmoid.configuration.sembrado) {
                favoritesModel.portOldFavorites(["onda-frecuencia.desktop", "google-chrome.desktop", "onda-whatsapp.desktop", "com.anthropic.Claude.desktop", "onda-tienda.desktop", "onda-archivos.desktop", "steam.desktop",
                    "onda-youtube.desktop", "onda-instagram.desktop", "onda-facebook.desktop", "onda-gmail.desktop", "com.microsoft.VSCode.desktop", "org.kde.konsole.desktop", "onda-musica.desktop",
                    "net.lutris.Lutris.desktop", "libreoffice-writer.desktop", "onda-pdf.desktop", "onda-galeria.desktop", "org.kde.spectacle.desktop", "onda-tareas.desktop", "onda-ajustes.desktop"])
                Plasmoid.configuration.sembrado = true
            }
            refresh()
        }
        onRefreshed: raiz.arma()
    }
    Kicker.RunnerModel { id: busca; appletInterface: raiz; mergeResults: true; favoritesModel: arbol.favoritesModel }
    Kicker.RecentUsageModel { id: papeles; shownItems: Kicker.RecentUsageModel.OnlyDocs; ordering: 0 }
    Kicker.RecentUsageModel { id: masUsadas; shownItems: Kicker.RecentUsageModel.OnlyApps; ordering: 1 }
    // Nombres de categoria como en el diseno de Onda; las que no estan aca conservan el suyo.
    readonly property var alias: ({ "Desarrollo": "Creador", "Gráficos": "Diseño", "Educación": "Estudio", "Ciencia y matemáticas": "Estudio", "Oficina": "Estudio", "Utilidades": "Herramientas" })
    readonly property var ocultas: ["Ayuda"]
    function arma() {
        const l = [{ nombre: "Diario", modelo: arbol.favoritesModel }]
        for (let i = 0; i < arbol.count; i++) {
            const m = arbol.modelForRow(i)
            const n = arbol.labelForRow(i)
            if (m && m.count > 0 && ocultas.indexOf(n) < 0) l.push({ nombre: l.length === 1 ? "Todo" : alias[n] && !l.some(x => x.nombre === alias[n]) ? alias[n] : n, modelo: m })
        }
        categorias = l
    }
    Connections { target: Plasmoid; function onActivated() { if (!raiz.abierto) raiz.modo = "inicio"; raiz.abierto = !raiz.abierto } }

    compactRepresentation: MouseArea {
        id: c
        // La caja Buscar va pegada al boton, como en Windows. En pantallas chicas o barras de costado queda solo el boton.
        readonly property bool caja: Plasmoid.configuration.buscar && raiz.Screen.width >= 1200 && Plasmoid.formFactor === PlasmaCore.Types.Horizontal
        readonly property real lado: Math.min(caja ? height : width, height)
        readonly property bool conVentanas: caja && Plasmoid.configuration.ventanas
        Layout.minimumWidth: caja ? height + pildora.width + 8 + (conVentanas ? 46 : 0) : height; Layout.preferredWidth: Layout.minimumWidth; Layout.maximumWidth: Layout.minimumWidth; hoverEnabled: true
        property bool estaba: false; property string era: ""; Component.onCompleted: raiz.boton = pildora
        function zona(x) { return !caja || x < lado ? "inicio" : x < lado + pildora.width + 4 ? "buscar" : "ventanas" } readonly property string sobre: containsMouse ? zona(mouseX) : ""
        onPressed: { estaba = raiz.abierto; era = raiz.modo }
        onClicked: e => { const z = zona(e.x); if (z === "ventanas") { raiz.abierto = false; orden.connectSource("qdbus6 org.kde.kglobalaccel /component/kwin invokeShortcut Overview"); return } if (estaba && era === z) { raiz.abierto = false; return } raiz.abierto = false; raiz.modo = z; raiz.abierto = true }
        Accessible.role: Accessible.Button; Accessible.name: "Aplicaciones"; Accessible.onPressAction: { raiz.modo = "inicio"; raiz.abierto = !raiz.abierto }
        Rectangle { x: ((c.caja ? c.lado : parent.width) - width) / 2; anchors.verticalCenter: parent.verticalCenter; width: c.lado - 12; height: width; radius: width * 0.29
            color: raiz.abierto && raiz.modo === "inicio" ? "#80ffffff" : c.sobre === "inicio" ? "#48ffffff" : "#2effffff"; border.width: 1; border.color: "#5cffffff"; scale: c.pressed && c.sobre === "inicio" ? 0.9 : 1
            Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
            Behavior on color { ColorAnimation { duration: 140 } }
            Glifo { nombre: "puntos"; grosor: 3; tam: parent.width * 0.62; anchors.centerIn: parent } }
        Rectangle { id: pildora; visible: c.caja; x: c.lado; width: raiz.Screen.width >= 1500 ? 208 : 168; height: Math.min(42, c.height - 18); radius: height / 2; anchors.verticalCenter: parent.verticalCenter; readonly property bool viva: raiz.abierto && raiz.modo === "buscar"; color: viva ? "#4cffffff" : c.sobre === "buscar" ? "#38ffffff" : "#24ffffff"; border.width: 1; border.color: viva ? "#b3ffffff" : "#5cffffff"; Accessible.role: Accessible.Button; Accessible.name: "Buscar"; Accessible.onPressAction: { raiz.abierto = false; raiz.modo = "buscar"; raiz.abierto = true } Behavior on color { ColorAnimation { duration: 140 } }
            Glifo { id: lu; x: 14; nombre: "lupa"; tam: 19; anchors.verticalCenter: parent.verticalCenter } Letra { id: pt; anchors { left: lu.right; leftMargin: 10; verticalCenter: parent.verticalCenter } readonly property bool hay: pildora.viva && cajon.escrito !== ""; text: hay ? cajon.escrito : "Buscar"; opacity: pildora.viva && !hay ? 0.75 : 1; elide: Text.ElideLeft; width: Math.min(implicitWidth, pildora.width - 62); font.pixelSize: 15 }
            Rectangle { visible: pildora.viva; x: pt.x + (pt.hay ? pt.width + 1 : -2); width: 1.6; height: 19; color: "#ffffff"; anchors.verticalCenter: parent.verticalCenter; SequentialAnimation on opacity { running: pildora.viva; loops: Animation.Infinite; PropertyAction { value: 1 } PauseAnimation { duration: 530 } PropertyAction { value: 0 } PauseAnimation { duration: 530 } } } }
        // Todas las ventanas abiertas a la vez, como el boton de Windows
        Rectangle { visible: c.conVentanas; x: pildora.x + pildora.width + 8; width: 40; height: 40; radius: 12; anchors.verticalCenter: parent.verticalCenter; color: c.sobre === "ventanas" ? (c.pressed ? "#59ffffff" : "#33ffffff") : "transparent"; Behavior on color { ColorAnimation { duration: 140 } } Accessible.role: Accessible.Button; Accessible.name: "Ver las ventanas abiertas"; Accessible.onPressAction: orden.connectSource("qdbus6 org.kde.kglobalaccel /component/kwin invokeShortcut Overview"); Glifo { anchors.centerIn: parent; nombre: "copiar"; tam: 23; scale: c.pressed && c.sobre === "ventanas" ? 0.88 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } } }
    }

    // Zona para soltar: cubre el escritorio y deja libre la barra, que recibe la app por su cuenta.
    Window {
        id: zona; visible: false; color: "transparent"; flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.Tool; title: "Soltar app"
        x: raiz.Screen.virtualX; y: raiz.Screen.virtualY; width: raiz.Screen.width; height: raiz.Screen.height - 80
        DropArea { id: cae; anchors.fill: parent; onDropped: e => { cajon.suelta(); e.accept(Qt.LinkAction) } }
        Rectangle { anchors.fill: parent; anchors.margins: 14; radius: 28; color: cae.containsDrag ? "#1fffffff" : "transparent"; border.width: 2; border.color: "#80ffffff" }
        Rectangle { anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 40 } width: zt.implicitWidth + 44; height: 46; radius: 23; color: "#c02a1836"; border.width: 1; border.color: "#70ffffff"
            Letra { id: zt; anchors.centerIn: parent; text: "Suelta aquí para tu pantalla de inicio, o en la barra"; font.pixelSize: 15 } }
    }

    PlasmaCore.Dialog {
        id: d
        visible: raiz.abierto; hideOnWindowDeactivate: true; type: PlasmaCore.Dialog.PopupMenu; location: PlasmaCore.Types.Floating
        flags: Qt.WindowStaysOnTopHint
        onVisibleChanged: { if (visible) { ubica(); requestActivate(); cajon.entra() } else raiz.abierto = false }
        onWidthChanged: ubica(); onHeightChanged: ubica()
        function ubica() {
            const g = Qt.rect(raiz.Screen.virtualX, raiz.Screen.virtualY, raiz.Screen.width, raiz.Screen.height)
            if (raiz.modo === "buscar" && raiz.boton) { const p = raiz.boton.mapToGlobal(raiz.boton.width / 2, 0); x = Math.max(g.x + 14, Math.min(g.x + g.width - width - 14, p.x - width / 2)); y = g.y + g.height - 82 - height }
            else if (cajon.grande) { x = g.x; y = g.y } else if (cajon.enLista) { x = g.x + 14; y = g.y + g.height - 82 - height } else { x = g.x + (g.width - width) / 2; y = g.y + Math.max(raiz.forma === "completo" ? 50 : 56, (g.height - 76 - height) / 2 + 14) }
        }
        mainItem: Cajon { id: cajon; soloBusca: raiz.modo === "buscar"; categorias: raiz.categorias; runner: busca; diario: arbol.favoritesModel; onCierra: raiz.abierto = false; onAparta: si => { d.hideOnWindowDeactivate = !si; d.opacity = si ? 0 : 1; zona.visible = si }
            recientes: papeles; usadas: masUsadas
            readonly property real extra: editando ? 300 : Plasmoid.configuration.celular && raiz.forma === "ventana" ? 244 : 0
            // Crece con las filas hasta donde alcance la pantalla: con iconos grandes no hay que rodar tanto.
            width: soloBusca ? Math.min(900, raiz.Screen.width - 60) : grande ? raiz.Screen.width - d.margins.left - d.margins.right : Math.min(raiz.Screen.width - 60, raiz.forma === "completo" ? raiz.Screen.width - 60 : raiz.forma === "lista" ? 400 + extra : 948 + extra)
            height: soloBusca ? Math.min(600, raiz.Screen.height - 130) : grande ? raiz.Screen.height - 78 - d.margins.top - d.margins.bottom : raiz.forma === "completo" ? raiz.Screen.height - 150 : raiz.forma === "lista" ? Math.min(700, raiz.Screen.height - 170) : Math.min(raiz.Screen.height - 170, Math.max(editando ? 600 : 460, justo)) }
    }
}
