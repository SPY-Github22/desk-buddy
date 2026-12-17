import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: drawer
    property string musicTrack: ""
    property bool musicPlaying: false
    property real cpuPercent: 0
    property real memPercent: 0
    property int batteryPercent: -1
    property string noteText: ""
    property bool shown: false

    signal mediaCommand(string command)
    signal noteEdited(string text)
    signal openSettings()

    visible: opacity > 0.01
    opacity: shown ? 1.0 : 0.0
    width: 256
    height: 170
    radius: 14
    color: "#F00F172A"
    border.color: "#475569"
    border.width: 1.5

    Behavior on opacity {
        NumberAnimation { duration: 160 }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 10
        spacing: 6

        // System HUD row
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            Text {
                text: "CPU " + Math.round(drawer.cpuPercent) + "%"
                color: drawer.cpuPercent >= 80 ? "#FCA5A5" : "#94A3B8"
                font.pixelSize: 11
                font.bold: true
            }
            Text {
                text: "RAM " + Math.round(drawer.memPercent) + "%"
                color: drawer.memPercent >= 85 ? "#FCA5A5" : "#94A3B8"
                font.pixelSize: 11
                font.bold: true
            }
            Text {
                visible: drawer.batteryPercent >= 0
                text: "BAT " + drawer.batteryPercent + "%"
                color: drawer.batteryPercent <= 20 ? "#FDE68A" : "#86EFAC"
                font.pixelSize: 11
                font.bold: true
            }
            Item { Layout.fillWidth: true }
            Rectangle {
                width: 24; height: 22; radius: 6
                color: gearHover.containsMouse ? "#334155" : "#1E293B"
                Text { anchors.centerIn: parent; text: "⚙"; color: "#E2E8F0"; font.pixelSize: 12 }
                MouseArea {
                    id: gearHover; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                    onClicked: drawer.openSettings()
                }
            }
        }

        // Media controls row
        Rectangle {
            Layout.fillWidth: true
            height: 34
            radius: 8
            color: "#1E293B"

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 8
                anchors.rightMargin: 6
                spacing: 4

                Text {
                    Layout.fillWidth: true
                    text: drawer.musicTrack.length > 0 ? drawer.musicTrack : "No active media"
                    color: drawer.musicPlaying ? "#E2E8F0" : "#64748B"
                    font.pixelSize: 11
                    elide: Text.ElideRight
                }

                Rectangle {
                    width: 24; height: 24; radius: 12
                    color: prevArea.containsMouse ? "#334155" : "transparent"
                    Text { anchors.centerIn: parent; text: "⏮"; color: "#E2E8F0"; font.pixelSize: 11 }
                    MouseArea { id: prevArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: drawer.mediaCommand("Previous") }
                }
                Rectangle {
                    width: 24; height: 24; radius: 12
                    color: playArea.containsMouse ? "#334155" : "transparent"
                    Text { anchors.centerIn: parent; text: drawer.musicPlaying ? "❚❚" : "▶"; color: "#38BDF8"; font.pixelSize: 10 }
                    MouseArea { id: playArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: drawer.mediaCommand("PlayPause") }
                }
                Rectangle {
                    width: 24; height: 24; radius: 12
                    color: nextArea.containsMouse ? "#334155" : "transparent"
                    Text { anchors.centerIn: parent; text: "⏭"; color: "#E2E8F0"; font.pixelSize: 11 }
                    MouseArea { id: nextArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: drawer.mediaCommand("Next") }
                }
            }
        }

        // Quick Scratchpad Note
        TextArea {
            id: noteArea
            Layout.fillWidth: true
            Layout.fillHeight: true
            placeholderText: "Quick note (auto-saved)..."
            text: drawer.noteText
            wrapMode: TextEdit.Wrap
            color: "#F8FAFC"
            placeholderTextColor: "#64748B"
            font.pixelSize: 11
            background: Rectangle {
                radius: 8
                color: "#1E293B"
                border.color: noteArea.activeFocus ? "#38BDF8" : "#334155"
                border.width: 1
            }
            onTextChanged: {
                if (text !== drawer.noteText) {
                    drawer.noteEdited(text)
                }
            }
        }
    }
}
