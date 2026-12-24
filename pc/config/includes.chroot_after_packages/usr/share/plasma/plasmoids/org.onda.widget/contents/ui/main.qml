import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
// Un solo widget que puede ser varios: la configuracion «que» dice cual. Se agregan desde Ajustes, en Widgets.
PlasmoidItem { id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    readonly property var conf: Plasmoid.configuration
    readonly property var nombres: ({ musica: "Música", pendientes: "Pendientes", interruptores: "Interruptores", clima: "Clima", calendario: "Calendario", fotos: "Fotos", tiempo: "Temporizador", bateria: "Batería", notas: "Notas" })
    Plasmoid.title: nombres[conf.que] || "Widget"
    function escribe() { Plasmoid.status = PlasmaCore.Types.AcceptingInputStatus }
    fullRepresentation: Item { Layout.minimumWidth: 160; Layout.minimumHeight: 150; Layout.preferredWidth: 200; Layout.preferredHeight: 190
        Rectangle { anchors.fill: parent; radius: 26; color: "#584a1846" }
        Rectangle { id: marco; anchors.fill: parent; radius: 26; border.width: 1.2; border.color: "#70ffffff"; gradient: Gradient { GradientStop { position: 0; color: "#4affffff" } GradientStop { position: 0.35; color: "#26ffffff" } GradientStop { position: 1; color: "#38ffffff" } } }
        Loader { anchors.fill: parent; source: { const q = raiz.conf.que; return raiz.nombres[q] ? "W" + q.charAt(0).toUpperCase() + q.slice(1) + ".qml" : "" } } } }
