import QtQuick
import QtQuick.Controls

Window {
    id: root
    width: 1280
    height: 720
    visible: true
    color: "transparent"
    title: "DeskBuddy"
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool

    Shortcut {
        sequence: "Escape"
        onActivated: buddy.hideOverlay()
    }

    Item {
        id: buddyStage
        x: buddy.buddyX
        y: buddy.buddyY
        width: 260
        height: 290

        HoverHandler {
            id: stageHover
            onHoveredChanged: buddy.setHovered(hovered)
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
            anchors.topMargin: 84
            mood: buddy.mood
            facingRight: buddy.facingRight

            MouseArea {
                id: mascotMouse
                anchors.fill: parent
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                hoverEnabled: true
                cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor

                property point pressStagePos: Qt.point(0, 0)
                property real startBuddyX: 0
                property real startBuddyY: 0
                property bool dragStarted: false

                onPressed: function(mouse) {
                    if (mouse.button === Qt.RightButton) {
                        contextMenu.popup()
                        return
                    }
                    var globalPt = mascotMouse.mapToItem(null, mouse.x, mouse.y)
                    pressStagePos = globalPt
                    startBuddyX = buddy.buddyX
                    startBuddyY = buddy.buddyY
                    dragStarted = false
                    buddy.setDragActive(true)
                }

                onPositionChanged: function(mouse) {
                    if (!(mouse.buttons & Qt.LeftButton))
                        return
                    var globalPt = mascotMouse.mapToItem(null, mouse.x, mouse.y)
                    var dx = globalPt.x - pressStagePos.x
                    var dy = globalPt.y - pressStagePos.y
                    if (!dragStarted && (dx * dx + dy * dy > 16)) {
                        dragStarted = true
                    }
                    if (dragStarted) {
                        buddy.moveTo(startBuddyX + dx, startBuddyY + dy)
                    }
                }

                onReleased: function(mouse) {
                    buddy.setDragActive(false)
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
            anchors.bottomMargin: 6
            timerText: buddy.timerText
            running: buddy.timerRunning
            phase: buddy.focusPhase
            shown: buddy.hovered || buddy.timerRunning
            onToggleClicked: buddy.toggleFocus()
            onResetClicked: buddy.resetFocus()
        }

        Menu {
            id: contextMenu
            MenuItem {
                text: buddy.walkEnabled ? "Pause Walking" : "Walk Around"
                onTriggered: buddy.toggleWalk()
            }
            MenuSeparator {}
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
