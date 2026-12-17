import QtQuick

Item {
    id: mascotRoot
    width: 128
    height: 128

    property string mood: "idle"
    property bool blinking: false

    function playBounce() {
        bounceAnim.restart()
    }

    function bodyColorForMood(m) {
        if (m === "happy" || m === "petted") return "#6EE7B7"
        if (m === "focusing") return "#7DD3FC"
        if (m === "break_time") return "#FDE68A"
        if (m === "jamming") return "#C4B5FD"
        if (m === "overloaded") return "#FCA5A5"
        if (m === "sleeping") return "#94A3B8"
        return "#5EEAD4"
    }

    function borderColorForMood(m) {
        if (m === "happy" || m === "petted") return "#059669"
        if (m === "focusing") return "#0284C7"
        if (m === "break_time") return "#D97706"
        if (m === "jamming") return "#7C3AED"
        if (m === "overloaded") return "#DC2626"
        if (m === "sleeping") return "#475569"
        return "#0F766E"
    }

    Timer {
        interval: 3400
        running: mascotRoot.mood !== "sleeping"
        repeat: true
        onTriggered: blinkTimer.restart()
    }

    Timer {
        id: blinkTimer
        interval: 140
        onRunningChanged: mascotRoot.blinking = running
    }

    SequentialAnimation {
        id: idleBob
        running: true
        loops: Animation.Infinite
        NumberAnimation {
            target: bodyWrapper
            property: "y"
            from: 0
            to: mascotRoot.mood === "jamming" ? -8 : -4
            duration: mascotRoot.mood === "jamming" ? 380 : 1400
            easing.type: Easing.InOutSine
        }
        NumberAnimation {
            target: bodyWrapper
            property: "y"
            from: mascotRoot.mood === "jamming" ? -8 : -4
            to: 0
            duration: mascotRoot.mood === "jamming" ? 380 : 1400
            easing.type: Easing.InOutSine
        }
    }

    SequentialAnimation {
        id: bounceAnim
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 1.14; duration: 90; easing.type: Easing.OutQuad }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 0.86; duration: 90; easing.type: Easing.OutQuad }
        }
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 0.94; duration: 110; easing.type: Easing.OutQuad }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 1.08; duration: 110; easing.type: Easing.OutQuad }
        }
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 1.0; duration: 140; easing.type: Easing.OutBack }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 1.0; duration: 140; easing.type: Easing.OutBack }
        }
    }

    // Ground shadow
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 6
        width: 82
        height: 14
        radius: 7
        color: "#44000000"
    }

    Item {
        id: bodyWrapper
        width: parent.width
        height: parent.height

        transform: Scale {
            id: bodyScale
            origin.x: mascotRoot.width / 2
            origin.y: mascotRoot.height - 12
        }

        // Little ears / antenna nubs
        Rectangle {
            x: 24
            y: 18
            width: 22
            height: 28
            radius: 11
            rotation: -18
            color: mascotRoot.bodyColorForMood(mascotRoot.mood)
            border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
            border.width: 3
        }
        Rectangle {
            x: 82
            y: 18
            width: 22
            height: 28
            radius: 11
            rotation: 18
            color: mascotRoot.bodyColorForMood(mascotRoot.mood)
            border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
            border.width: 3
        }

        // Main body
        Rectangle {
            id: mainBody
            x: 16
            y: 26
            width: 96
            height: 86
            radius: 42
            color: mascotRoot.bodyColorForMood(mascotRoot.mood)
            border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
            border.width: 3

            Behavior on color { ColorAnimation { duration: 250 } }
            Behavior on border.color { ColorAnimation { duration: 250 } }

            // Soft highlight
            Rectangle {
                x: 16
                y: 10
                width: 28
                height: 12
                radius: 6
                rotation: -15
                color: "#55FFFFFF"
            }

            // Left Eye
            Rectangle {
                x: 24
                y: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 36 : 30
                width: 12
                height: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 3 : (mascotRoot.mood === "happy" ? 10 : 15)
                radius: 6
                color: "#0F172A"
            }

            // Right Eye
            Rectangle {
                x: 60
                y: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 36 : 30
                width: 12
                height: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 3 : (mascotRoot.mood === "happy" ? 10 : 15)
                radius: 6
                color: "#0F172A"
            }

            // Blush cheeks
            Rectangle {
                x: 13
                y: 45
                width: 12
                height: 7
                radius: 3.5
                color: "#FB7185"
                opacity: (mascotRoot.mood === "happy" || mascotRoot.mood === "petted") ? 0.75 : 0.35
            }
            Rectangle {
                x: 71
                y: 45
                width: 12
                height: 7
                radius: 3.5
                color: "#FB7185"
                opacity: (mascotRoot.mood === "happy" || mascotRoot.mood === "petted") ? 0.75 : 0.35
            }

            // Mouth
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                y: 50
                width: mascotRoot.mood === "happy" || mascotRoot.mood === "petted" ? 16 : 10
                height: mascotRoot.mood === "overloaded" ? 7 : 4
                radius: 3
                color: "#0F172A"
            }
        }

        // Mood status badge (top-right)
        Rectangle {
            visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "jamming" || mascotRoot.mood === "overloaded" || mascotRoot.mood === "sleeping"
            x: 92
            y: 12
            width: 26
            height: 26
            radius: 13
            color: "#0F172A"
            border.color: "#E2E8F0"
            border.width: 1.5

            Text {
                anchors.centerIn: parent
                color: "#F8FAFC"
                font.pixelSize: 13
                text: {
                    if (mascotRoot.mood === "focusing") return "⏱"
                    if (mascotRoot.mood === "jamming") return "♪"
                    if (mascotRoot.mood === "overloaded") return "!"
                    if (mascotRoot.mood === "sleeping") return "z"
                    return ""
                }
            }
        }
    }
}
