// La entrada al escritorio: sigue donde quedo la pantalla de encendido, con el mismo logo y fondo, y se va suave.
import QtQuick
Rectangle {
    id: r
    property int stage; property real va: 0
    color: "#1c0c14"
    onStageChanged: { va = Math.min(1, stage / 6); if (stage >= 6) todo.opacity = 0 }
    Item {
        id: todo; anchors.fill: parent
        Behavior on opacity { NumberAnimation { duration: 260; easing.type: Easing.InOutQuad } }
        Image { id: logo; source: "logo.png"; anchors.centerIn: parent; anchors.verticalCenterOffset: -r.height * 0.045; asynchronous: false; smooth: true }
        Rectangle {
            anchors { horizontalCenter: parent.horizontalCenter; top: logo.bottom; topMargin: r.height * 0.06 }
            width: Math.max(180, r.width * 0.18); height: 5; radius: 3; color: "#4a3340"
            Rectangle { height: parent.height; radius: 3; color: "#ff8a66"; width: Math.max(height, parent.width * r.va); Behavior on width { NumberAnimation { duration: 500; easing.type: Easing.OutCubic } } }
        }
    }
}
