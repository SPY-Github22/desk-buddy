import QtQuick

Item {
    id: mascotRoot
    width: 144
    height: 154

    property string mood: "idle"
    property bool facingRight: true
    property bool blinking: false
    property real walkPhase: 0.0
    property real lookOffsetX: 0.0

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

    function limbColorForMood(m) {
        if (m === "happy" || m === "petted") return "#34D399"
        if (m === "focusing") return "#38BDF8"
        if (m === "break_time") return "#FBBF24"
        if (m === "jamming") return "#A78BFA"
        if (m === "overloaded") return "#F87171"
        if (m === "sleeping") return "#64748B"
        return "#2DD4BF"
    }

    readonly property bool isWalking: mood === "walking"
    readonly property bool isJamming: mood === "jamming"
    readonly property bool isHappy: mood === "happy" || mood === "petted"
    readonly property real strideAngle: isWalking ? Math.sin(walkPhase * Math.PI * 2) * 28 : 0
    readonly property real jamAngle: isJamming ? Math.sin(walkPhase * Math.PI * 2) * 22 : 0
    readonly property real faceShiftX: isWalking ? (facingRight ? 5 : -5) : lookOffsetX

    // Continuous phase driver for walking, jamming, and waving
    NumberAnimation on walkPhase {
        from: 0.0
        to: 1.0
        duration: mascotRoot.isJamming ? 650 : 720
        loops: Animation.Infinite
        running: mascotRoot.isWalking || mascotRoot.isJamming || mascotRoot.isHappy
    }

    // Periodic eye blink
    Timer {
        interval: 3400
        running: mascotRoot.mood !== "sleeping" && mascotRoot.mood !== "petted" && mascotRoot.mood !== "happy"
        repeat: true
        onTriggered: blinkTimer.restart()
    }

    Timer {
        id: blinkTimer
        interval: 140
        onRunningChanged: mascotRoot.blinking = running
    }

    // Occasional idle eye glance
    Timer {
        interval: 2600
        running: mascotRoot.mood === "idle"
        repeat: true
        onTriggered: {
            var r = Math.random()
            mascotRoot.lookOffsetX = r < 0.33 ? -3.5 : (r < 0.66 ? 3.5 : 0.0)
        }
    }

    SequentialAnimation {
        id: idleBob
        running: true
        loops: Animation.Infinite
        NumberAnimation {
            target: bodyWrapper
            property: "y"
            from: 0
            to: mascotRoot.isJamming ? -7 : (mascotRoot.isWalking ? -4 : -3)
            duration: mascotRoot.isJamming ? 320 : (mascotRoot.isWalking ? 180 : 1400)
            easing.type: Easing.InOutSine
        }
        NumberAnimation {
            target: bodyWrapper
            property: "y"
            from: mascotRoot.isJamming ? -7 : (mascotRoot.isWalking ? -4 : -3)
            to: 0
            duration: mascotRoot.isJamming ? 320 : (mascotRoot.isWalking ? 180 : 1400)
            easing.type: Easing.InOutSine
        }
    }

    SequentialAnimation {
        id: bounceAnim
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 1.15; duration: 90; easing.type: Easing.OutQuad }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 0.85; duration: 90; easing.type: Easing.OutQuad }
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
        anchors.bottomMargin: 4
        width: 82
        height: 12
        radius: 6
        color: "#44000000"
    }

    Item {
        id: bodyWrapper
        width: parent.width
        height: parent.height

        transform: Scale {
            id: bodyScale
            origin.x: mascotRoot.width / 2
            origin.y: mascotRoot.height - 14
        }

        // Left Leg + Foot
        Item {
            x: 46
            y: 106
            width: 18
            height: 38
            transformOrigin: Item.Top
            rotation: mascotRoot.isWalking ? mascotRoot.strideAngle : (mascotRoot.isJamming ? -8 : 0)

            Rectangle {
                x: 3
                y: 0
                width: 12
                height: 28
                radius: 6
                color: mascotRoot.limbColorForMood(mascotRoot.mood)
                border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
                border.width: 2.5
            }
            Rectangle {
                x: mascotRoot.facingRight ? 2 : -2
                y: 24
                width: 18
                height: 11
                radius: 5.5
                color: mascotRoot.borderColorForMood(mascotRoot.mood)
            }
        }

        // Right Leg + Foot
        Item {
            x: 80
            y: 106
            width: 18
            height: 38
            transformOrigin: Item.Top
            rotation: mascotRoot.isWalking ? -mascotRoot.strideAngle : (mascotRoot.isJamming ? 8 : 0)

            Rectangle {
                x: 3
                y: 0
                width: 12
                height: 28
                radius: 6
                color: mascotRoot.limbColorForMood(mascotRoot.mood)
                border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
                border.width: 2.5
            }
            Rectangle {
                x: mascotRoot.facingRight ? 2 : -2
                y: 24
                width: 18
                height: 11
                radius: 5.5
                color: mascotRoot.borderColorForMood(mascotRoot.mood)
            }
        }

        // Left Arm + Hand
        Item {
            x: 16
            y: 62
            width: 14
            height: 36
            transformOrigin: Item.Top
            rotation: {
                if (mascotRoot.isHappy) return 125 + Math.sin(mascotRoot.walkPhase * Math.PI * 2) * 18
                if (mascotRoot.isJamming) return 70 + mascotRoot.jamAngle
                if (mascotRoot.isWalking) return -mascotRoot.strideAngle
                if (mascotRoot.mood === "overloaded") return 35
                if (mascotRoot.mood === "focusing") return -14
                return 14
            }

            Rectangle {
                x: 1
                y: 0
                width: 12
                height: 30
                radius: 6
                color: mascotRoot.limbColorForMood(mascotRoot.mood)
                border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
                border.width: 2.5
            }
            Rectangle {
                x: 0
                y: 24
                width: 14
                height: 12
                radius: 6
                color: mascotRoot.bodyColorForMood(mascotRoot.mood)
                border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
                border.width: 2
            }
        }

        // Right Arm + Hand
        Item {
            x: 114
            y: 62
            width: 14
            height: 36
            transformOrigin: Item.Top
            rotation: {
                if (mascotRoot.isHappy) return -125 - Math.sin(mascotRoot.walkPhase * Math.PI * 2) * 18
                if (mascotRoot.isJamming) return -70 - mascotRoot.jamAngle
                if (mascotRoot.isWalking) return mascotRoot.strideAngle
                if (mascotRoot.mood === "overloaded") return -35
                if (mascotRoot.mood === "focusing") return 14
                return -14
            }

            Rectangle {
                x: 1
                y: 0
                width: 12
                height: 30
                radius: 6
                color: mascotRoot.limbColorForMood(mascotRoot.mood)
                border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
                border.width: 2.5
            }
            Rectangle {
                x: 0
                y: 24
                width: 14
                height: 12
                radius: 6
                color: mascotRoot.bodyColorForMood(mascotRoot.mood)
                border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
                border.width: 2
            }
        }

        // Ears / antenna nubs
        Rectangle {
            x: 32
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
            x: 90
            y: 18
            width: 22
            height: 28
            radius: 11
            rotation: 18
            color: mascotRoot.bodyColorForMood(mascotRoot.mood)
            border.color: mascotRoot.borderColorForMood(mascotRoot.mood)
            border.width: 3
        }

        // Main Body
        Rectangle {
            id: mainBody
            x: 24
            y: 28
            width: 96
            height: 84
            radius: 40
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

            // Face Group (shifts slightly toward look/walk direction)
            Item {
                id: faceGroup
                x: mascotRoot.faceShiftX
                y: 0
                width: parent.width
                height: parent.height

                Behavior on x { NumberAnimation { duration: 180; easing.type: Easing.OutQuad } }

                // Focused Eyebrows
                Rectangle {
                    visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "overloaded"
                    x: 21
                    y: 22
                    width: 16
                    height: 3
                    radius: 1.5
                    rotation: mascotRoot.mood === "focusing" ? 16 : -18
                    color: "#0F172A"
                }
                Rectangle {
                    visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "overloaded"
                    x: 59
                    y: 22
                    width: 16
                    height: 3
                    radius: 1.5
                    rotation: mascotRoot.mood === "focusing" ? -16 : 18
                    color: "#0F172A"
                }

                // Left Eye (adapts to mood)
                Item {
                    x: 23
                    y: 28
                    width: 14
                    height: 16

                    // Normal / Blinking / Focusing / Sleeping
                    Rectangle {
                        visible: !mascotRoot.isHappy && mascotRoot.mood !== "overloaded"
                        anchors.centerIn: parent
                        width: 12
                        height: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 3 : (mascotRoot.mood === "focusing" ? 10 : 15)
                        radius: 6
                        color: "#0F172A"

                        Rectangle {
                            visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                            x: 3
                            y: 2
                            width: 4
                            height: 4
                            radius: 2
                            color: "#FFFFFF"
                        }
                    }

                    // Happy / Petted (^ ^)
                    Text {
                        visible: mascotRoot.isHappy
                        anchors.centerIn: parent
                        text: mascotRoot.mood === "petted" ? "◡" : "^"
                        font.pixelSize: 18
                        font.bold: true
                        color: "#0F172A"
                    }

                    // Overloaded (> <)
                    Text {
                        visible: mascotRoot.mood === "overloaded"
                        anchors.centerIn: parent
                        text: ">"
                        font.pixelSize: 16
                        font.bold: true
                        color: "#0F172A"
                    }
                }

                // Right Eye (adapts to mood)
                Item {
                    x: 59
                    y: 28
                    width: 14
                    height: 16

                    Rectangle {
                        visible: !mascotRoot.isHappy && mascotRoot.mood !== "overloaded" && mascotRoot.mood !== "jamming"
                        anchors.centerIn: parent
                        width: 12
                        height: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 3 : (mascotRoot.mood === "focusing" ? 10 : 15)
                        radius: 6
                        color: "#0F172A"

                        Rectangle {
                            visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                            x: 3
                            y: 2
                            width: 4
                            height: 4
                            radius: 2
                            color: "#FFFFFF"
                        }
                    }

                    // Jamming wink
                    Text {
                        visible: mascotRoot.mood === "jamming"
                        anchors.centerIn: parent
                        text: "◡"
                        font.pixelSize: 18
                        font.bold: true
                        color: "#0F172A"
                    }

                    // Happy / Petted (^ ^)
                    Text {
                        visible: mascotRoot.isHappy
                        anchors.centerIn: parent
                        text: mascotRoot.mood === "petted" ? "◡" : "^"
                        font.pixelSize: 18
                        font.bold: true
                        color: "#0F172A"
                    }

                    // Overloaded (> <)
                    Text {
                        visible: mascotRoot.mood === "overloaded"
                        anchors.centerIn: parent
                        text: "<"
                        font.pixelSize: 16
                        font.bold: true
                        color: "#0F172A"
                    }
                }

                // Blush cheeks
                Rectangle {
                    x: 13
                    y: 45
                    width: 12
                    height: 7
                    radius: 3.5
                    color: "#FB7185"
                    opacity: mascotRoot.isHappy ? 0.85 : 0.35
                }
                Rectangle {
                    x: 71
                    y: 45
                    width: 12
                    height: 7
                    radius: 3.5
                    color: "#FB7185"
                    opacity: mascotRoot.isHappy ? 0.85 : 0.35
                }

                // Mouth (adapts to mood)
                Item {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 48
                    width: 24
                    height: 14

                    // Smile / Happy / Break
                    Text {
                        visible: mascotRoot.mood === "idle" || mascotRoot.mood === "walking" || mascotRoot.mood === "break_time"
                        anchors.centerIn: parent
                        text: "◡"
                        font.pixelSize: 14
                        font.bold: true
                        color: "#0F172A"
                    }

                    // Big grin (happy) or cat mouth (petted)
                    Text {
                        visible: mascotRoot.mood === "happy" || mascotRoot.mood === "petted"
                        anchors.centerIn: parent
                        text: mascotRoot.mood === "petted" ? "ω" : "▽"
                        font.pixelSize: 14
                        font.bold: true
                        color: "#0F172A"
                    }

                    // Singing (jamming)
                    Rectangle {
                        visible: mascotRoot.mood === "jamming"
                        anchors.centerIn: parent
                        width: 9
                        height: 9
                        radius: 4.5
                        color: "#0F172A"
                    }

                    // Focused / Sleeping / Overloaded
                    Rectangle {
                        visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "sleeping" || mascotRoot.mood === "overloaded"
                        anchors.centerIn: parent
                        width: mascotRoot.mood === "sleeping" ? 6 : 12
                        height: mascotRoot.mood === "overloaded" ? 6 : 3.5
                        radius: 2
                        color: "#0F172A"
                    }
                }
            }
        }

        // Mood status badge (top-right)
        Rectangle {
            visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "jamming" || mascotRoot.mood === "overloaded" || mascotRoot.mood === "sleeping" || mascotRoot.mood === "petted"
            x: 102
            y: 12
            width: 26
            height: 26
            radius: 13
            color: "#0F172A"
            border.color: "#E2E8F0"
            border.width: 1.5

            Text {
                anchors.centerIn: parent
                color: mascotRoot.mood === "petted" ? "#FB7185" : "#F8FAFC"
                font.pixelSize: 13
                text: {
                    if (mascotRoot.mood === "focusing") return "⏱"
                    if (mascotRoot.mood === "jamming") return "♪"
                    if (mascotRoot.mood === "overloaded") return "!"
                    if (mascotRoot.mood === "sleeping") return "z"
                    if (mascotRoot.mood === "petted") return "♥"
                    return ""
                }
            }
        }
    }
}
