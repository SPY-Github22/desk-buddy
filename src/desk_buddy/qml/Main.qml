import QtQuick
import QtQuick.Controls

Window {
    id: root
    width: 260
    height: 290
    visible: true
    color: "transparent"
    title: "DeskBuddy"
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool

    property bool hovered: false

    Shortcut {
        sequence: "Escape"
        onActivated: buddy.hideOverlay()
    }

    Item {
        id: container
        anchors.fill: parent

        HoverHandler {
            id: rootHover
            onHoveredChanged: root.hovered = hovered
        }

        SpeechBubble {
            id: speechBubble
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top
            anchors.topMargin: 6
            text: buddy.quipText
            shown: buddy.bubbleVisible
            onClicked: buddy.dismissBubble()
        }

        Mascot {
            id: mascot
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top
            anchors.topMargin: 86
            mood: buddy.mood

            MouseArea {
                id: mascotMouse
                anchors.fill: parent
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                hoverEnabled: true
                cursorShape: Qt.OpenHandCursor

                property point pressPos: Qt.point(0, 0)
                property bool dragStarted: false

                onPressed: function(mouse) {
                    if (mouse.button === Qt.RightButton) {
                        contextMenu.popup()
                        return
                    }
                    pressPos = Qt.point(mouse.x, mouse.y)
                    dragStarted = false
                }

                onPositionChanged: function(mouse) {
                    if ((mouse.buttons & Qt.LeftButton) && !dragStarted) {
                        var dx = mouse.x - pressPos.x
                        var dy = mouse.y - pressPos.y
                        if (dx * dx + dy * dy > 36) {
                            dragStarted = true
                            root.startSystemMove()
                        }
                    }
                }

                onClicked: function(mouse) {
                    if (mouse.button === Qt.LeftButton && !dragStarted) {
                        mascot.playBounce()
                        buddy.poke()
                    }
                }

                onDoubleClicked: function(mouse) {
                    if (mouse.button === Qt.LeftButton) {
                        mascot.playBounce()
                        buddy.pet()
                    }
                }
            }
        }

        FocusPill {
            id: focusPill
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 8
            timerText: buddy.timerText
            running: buddy.timerRunning
            phase: buddy.focusPhase
            shown: root.hovered || buddy.timerRunning
            onToggleClicked: buddy.toggleFocus()
            onResetClicked: buddy.resetFocus()
        }

        Menu {
            id: contextMenu
            MenuItem {
                text: buddy.timerRunning ? "Pause Focus" : "Start Focus"
                onTriggered: buddy.toggleFocus()
            }
            MenuItem {
                text: "Reset Timer"
                onTriggered: buddy.resetFocus()
            }
            MenuItem {
                text: "Skip Phase"
                onTriggered: buddy.skipPhase()
            }
            MenuSeparator {}
            MenuItem {
                text: buddy.muted ? "Wake Up" : "Mute (Sleep)"
                onTriggered: buddy.toggleMute()
            }
            MenuItem {
                text: "Hide Companion"
                onTriggered: buddy.hideOverlay()
            }
        }
    }
}
