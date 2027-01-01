import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.kicker as Kicker

PlasmoidItem {
    id: raiz
    preferredRepresentation: fullRepresentation
    fullRepresentation: compactRepresentation
    toolTipMainText: "Aplicaciones"; toolTipSubText: ""

    property bool abierto: false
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
                favoritesModel.portOldFavorites(["onda-frecuencia.desktop", "google-chrome.desktop", "onda-whatsapp.desktop", "com.anthropic.Claude.desktop", "org.kde.discover.desktop", "onda-archivos.desktop", "steam.desktop",
                    "onda-youtube.desktop", "onda-instagram.desktop", "onda-facebook.desktop", "onda-gmail.desktop", "com.microsoft.VSCode.desktop", "org.kde.konsole.desktop", "onda-musica.desktop",
                    "net.lutris.Lutris.desktop", "libreoffice-writer.desktop", "org.kde.okular.desktop", "onda-galeria.desktop", "org.kde.spectacle.desktop", "onda-tareas.desktop", "onda-ajustes.desktop"])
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
    Connections { target: Plasmoid; function onActivated() { raiz.abierto = !raiz.abierto } }

    compactRepresentation: MouseArea {
        id: c
        // La caja Buscar va pegada al boton, como en Windows. En pantallas chicas o barras de costado queda solo el boton.
        readonly property bool caja: Plasmoid.configuration.buscar && raiz.Screen.width >= 1200 && Plasmoid.formFactor === PlasmaCore.Types.Horizontal
        readonly property real lado: Math.min(caja ? height : width, height)
        Layout.minimumWidth: caja ? height + pildora.width + 8 : height; Layout.preferredWidth: Layout.minimumWidth; Layout.maximumWidth: Layout.minimumWidth; hoverEnabled: true
        property bool estaba: false
        onPressed: estaba = raiz.abierto; onClicked: raiz.abierto = !estaba
        Accessible.role: Accessible.Button; Accessible.name: "Aplicaciones"; Accessible.onPressAction: raiz.abierto = !raiz.abierto
        Rectangle { x: ((c.caja ? c.lado : parent.width) - width) / 2; anchors.verticalCenter: parent.verticalCenter; width: c.lado - 12; height: width; radius: width * 0.29
            color: raiz.abierto ? "#80ffffff" : c.containsMouse ? "#48ffffff" : "#2effffff"; border.width: 1; border.color: "#5cffffff"; scale: c.pressed ? 0.9 : 1
            Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
            Behavior on color { ColorAnimation { duration: 140 } }
            Glifo { nombre: "puntos"; grosor: 3; tam: parent.width * 0.62; anchors.centerIn: parent } }
        Rectangle { id: pildora; visible: c.caja; x: c.lado; width: raiz.Screen.width >= 1500 ? 208 : 168; height: Math.min(42, c.height - 18); radius: height / 2; anchors.verticalCenter: parent.verticalCenter; color: raiz.abierto ? "#4cffffff" : c.containsMouse ? "#38ffffff" : "#24ffffff"; border.width: 1; border.color: "#5cffffff"; Behavior on color { ColorAnimation { duration: 140 } }
            Glifo { id: lu; x: 14; nombre: "lupa"; tam: 19; anchors.verticalCenter: parent.verticalCenter } Letra { anchors { left: lu.right; leftMargin: 10; verticalCenter: parent.verticalCenter } text: "Buscar"; font.pixelSize: 15 } }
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
            if (cajon.grande) { x = g.x; y = g.y } else if (cajon.enLista) { x = g.x + 14; y = g.y + g.height - 82 - height } else { x = g.x + (g.width - width) / 2; y = g.y + Math.max(raiz.forma === "completo" ? 50 : 56, (g.height - 76 - height) / 2 + 14) }
        }
        mainItem: Cajon { id: cajon; categorias: raiz.categorias; runner: busca; diario: arbol.favoritesModel; onCierra: raiz.abierto = false; onAparta: si => { d.hideOnWindowDeactivate = !si; d.opacity = si ? 0 : 1; zona.visible = si }
            recientes: papeles; usadas: masUsadas
            readonly property real extra: editando ? 300 : Plasmoid.configuration.celular && raiz.forma === "ventana" ? 244 : 0
            // Crece con las filas hasta donde alcance la pantalla: con iconos grandes no hay que rodar tanto.
            width: grande ? raiz.Screen.width - d.margins.left - d.margins.right : Math.min(raiz.Screen.width - 60, raiz.forma === "completo" ? raiz.Screen.width - 60 : raiz.forma === "lista" ? 400 + extra : 948 + extra)
            height: grande ? raiz.Screen.height - 78 - d.margins.top - d.margins.bottom : raiz.forma === "completo" ? raiz.Screen.height - 150 : raiz.forma === "lista" ? Math.min(700, raiz.Screen.height - 170) : Math.min(raiz.Screen.height - 170, Math.max(editando ? 600 : 460, justo)) }
    }
}
