import QtQuick
import QtQuick.Layouts

Rectangle {
    id: pill
    property string timerText: "25:00"
    property bool running: false
    property string phase: "focus"
    property bool shown: false

    signal toggleClicked()
    signal resetClicked()
    signal drawerClicked()

    visible: opacity > 0.01
    opacity: shown ? 1.0 : 0.0
    width: 204
    height: 36
    radius: 18
    color: "#E60F172A"
    border.color: running ? "#38BDF8" : "#475569"
    border.width: 1.5

    Behavior on opacity {
        NumberAnimation { duration: 180 }
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 6
        spacing: 5

        Text {
            text: pill.phase === "focus" ? "FOCUS" : "BREAK"
            color: pill.phase === "focus" ? "#7DD3FC" : "#FDE68A"
            font.pixelSize: 10
            font.bold: true
        }

        Text {
            Layout.fillWidth: true
            text: pill.timerText
            color: "#F8FAFC"
            font.pixelSize: 13
            font.bold: true
            horizontalAlignment: Text.AlignCenter
        }

        Rectangle {
            width: 26
            height: 26
            radius: 13
            color: toggleArea.containsMouse ? "#334155" : "#1E293B"
            Text { anchors.centerIn: parent; text: pill.running ? "❚❚" : "▶"; color: "#F8FAFC"; font.pixelSize: 10 }
            MouseArea { id: toggleArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: pill.toggleClicked() }
        }

        Rectangle {
            width: 26
            height: 26
            radius: 13
            color: resetArea.containsMouse ? "#334155" : "#1E293B"
            Text { anchors.centerIn: parent; text: "↺"; color: "#CBD5E1"; font.pixelSize: 12 }
            MouseArea { id: resetArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: pill.resetClicked() }
        }

        Rectangle {
            width: 26
            height: 26
            radius: 13
            color: drawerArea.containsMouse ? "#334155" : "#1E293B"
            Text { anchors.centerIn: parent; text: "☰"; color: "#38BDF8"; font.pixelSize: 11 }
            MouseArea { id: drawerArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: pill.drawerClicked() }
        }
    }
}
