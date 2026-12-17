import QtQuick

Rectangle {
    id: bubble
    property string text: ""
    property bool shown: false

    signal clicked()

    visible: opacity > 0.01
    opacity: shown && text.length > 0 ? 1.0 : 0.0
    width: Math.min(244, Math.max(110, label.implicitWidth + 24))
    height: Math.min(76, label.implicitHeight + 18)
    radius: 12
    color: "#EE0F172A"
    border.color: "#475569"
    border.width: 1.5

    Behavior on opacity {
        NumberAnimation { duration: 180 }
    }

    Text {
        id: label
        anchors.centerIn: parent
        width: 220
        text: bubble.text
        color: "#F8FAFC"
        font.pixelSize: 12
        wrapMode: Text.WordWrap
        horizontalAlignment: Text.AlignHCenter
    }

    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: bubble.clicked()
    }
}
