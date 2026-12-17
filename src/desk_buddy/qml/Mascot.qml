import QtQuick

Item {
    id: mascotRoot
    width: 160 * scaleFactor
    height: 176 * scaleFactor

    property string mood: "idle"
    property string skin: "cat"         // "cat" | "fox" | "spirit" | "bot"
    property string theme: "sakura"     // "mint" | "sakura" | "lavender" | "sky" | "sunset"
    property string accessory: "headphones" // "none" | "headphones" | "glasses" | "bow" | "halo"
    property real scaleFactor: 1.0
    property bool facingRight: true
    property bool blinking: false
    property real walkPhase: 0.0
    property real lookOffsetX: 0.0

    function playBounce() {
        bounceAnim.restart()
    }

    function primaryColor() {
        if (mood === "sleeping") return "#CBD5E1"
        if (mood === "overloaded") return "#FECACA"
        if (theme === "mint") return "#A7F3D0"
        if (theme === "lavender") return "#DDD6FE"
        if (theme === "sky") return "#BAE6FD"
        if (theme === "sunset") return "#FDE68A"
        return "#FBCFE8" // sakura
    }

    function accentColor() {
        if (mood === "sleeping") return "#64748B"
        if (mood === "overloaded") return "#EF4444"
        if (theme === "mint") return "#10B981"
        if (theme === "lavender") return "#8B5CF6"
        if (theme === "sky") return "#0284C7"
        if (theme === "sunset") return "#F59E0B"
        return "#EC4899" // sakura
    }

    function outlineColor() {
        if (mood === "sleeping") return "#475569"
        if (mood === "overloaded") return "#B91C1C"
        return "#1E293B"
    }

    function outfitColor() {
        if (mood === "focusing") return "#38BDF8"
        if (mood === "jamming") return "#A78BFA"
        if (mood === "break_time") return "#FBBF24"
        return accentColor()
    }

    readonly property bool isWalking: mood === "walking"
    readonly property bool isJamming: mood === "jamming"
    readonly property bool isHappy: mood === "happy" || mood === "petted"
    readonly property real strideAngle: isWalking ? Math.sin(walkPhase * Math.PI * 2) * 28 : 0
    readonly property real jamAngle: isJamming ? Math.sin(walkPhase * Math.PI * 2) * 22 : 0
    readonly property real faceShiftX: isWalking ? (facingRight ? 5 : -5) : lookOffsetX

    NumberAnimation on walkPhase {
        from: 0.0
        to: 1.0
        duration: mascotRoot.isJamming ? 620 : 700
        loops: Animation.Infinite
        running: mascotRoot.isWalking || mascotRoot.isJamming || mascotRoot.isHappy
    }

    Timer {
        interval: 3200
        running: mascotRoot.mood !== "sleeping" && mascotRoot.mood !== "petted" && mascotRoot.mood !== "happy"
        repeat: true
        onTriggered: blinkTimer.restart()
    }

    Timer {
        id: blinkTimer
        interval: 130
        onRunningChanged: mascotRoot.blinking = running
    }

    Timer {
        interval: 2500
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
            to: mascotRoot.isJamming ? -6 : (mascotRoot.isWalking ? -4 : -2.5)
            duration: mascotRoot.isJamming ? 310 : (mascotRoot.isWalking ? 175 : 1350)
            easing.type: Easing.InOutSine
        }
        NumberAnimation {
            target: bodyWrapper
            property: "y"
            from: mascotRoot.isJamming ? -6 : (mascotRoot.isWalking ? -4 : -2.5)
            to: 0
            duration: mascotRoot.isJamming ? 310 : (mascotRoot.isWalking ? 175 : 1350)
            easing.type: Easing.InOutSine
        }
    }

    SequentialAnimation {
        id: bounceAnim
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 1.13; duration: 85; easing.type: Easing.OutQuad }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 0.87; duration: 85; easing.type: Easing.OutQuad }
        }
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 0.95; duration: 105; easing.type: Easing.OutQuad }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 1.06; duration: 105; easing.type: Easing.OutQuad }
        }
        ParallelAnimation {
            NumberAnimation { target: bodyScale; property: "xScale"; to: 1.0; duration: 130; easing.type: Easing.OutBack }
            NumberAnimation { target: bodyScale; property: "yScale"; to: 1.0; duration: 130; easing.type: Easing.OutBack }
        }
    }

    // Scalable 160x176 canvas
    Item {
        width: 160
        height: 176
        transform: Scale {
            xScale: mascotRoot.scaleFactor
            yScale: mascotRoot.scaleFactor
            origin.x: 0
            origin.y: 0
        }

        // Ground shadow
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 4
            width: 78
            height: 11
            radius: 5.5
            color: "#44000000"
        }

        Item {
            id: bodyWrapper
            width: parent.width
            height: parent.height

            transform: Scale {
                id: bodyScale
                origin.x: 80
                origin.y: 162
            }

            // Tail (for cat & fox)
            Rectangle {
                visible: mascotRoot.skin === "cat" || mascotRoot.skin === "fox"
                x: mascotRoot.facingRight ? 26 : 112
                y: 116
                width: mascotRoot.skin === "fox" ? 30 : 22
                height: mascotRoot.skin === "fox" ? 16 : 11
                radius: 8
                rotation: (mascotRoot.facingRight ? -28 : 28) + (mascotRoot.isWalking ? mascotRoot.strideAngle * 0.4 : 0)
                color: mascotRoot.skin === "fox" ? mascotRoot.accentColor() : mascotRoot.primaryColor()
                border.color: mascotRoot.outlineColor()
                border.width: 2.5
            }

            // Left Leg + Shoe
            Item {
                x: 56
                y: 132
                width: 18
                height: 36
                transformOrigin: Item.Top
                rotation: mascotRoot.isWalking ? mascotRoot.strideAngle : (mascotRoot.isJamming ? -8 : 0)

                Rectangle {
                    x: 4
                    y: 0
                    width: 10
                    height: 24
                    radius: 5
                    color: mascotRoot.primaryColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2.5
                }
                Rectangle {
                    x: mascotRoot.facingRight ? 2 : -2
                    y: 21
                    width: 17
                    height: 11
                    radius: 5.5
                    color: mascotRoot.outlineColor()
                }
            }

            // Right Leg + Shoe
            Item {
                x: 86
                y: 132
                width: 18
                height: 36
                transformOrigin: Item.Top
                rotation: mascotRoot.isWalking ? -mascotRoot.strideAngle : (mascotRoot.isJamming ? 8 : 0)

                Rectangle {
                    x: 4
                    y: 0
                    width: 10
                    height: 24
                    radius: 5
                    color: mascotRoot.primaryColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2.5
                }
                Rectangle {
                    x: mascotRoot.facingRight ? 2 : -2
                    y: 21
                    width: 17
                    height: 11
                    radius: 5.5
                    color: mascotRoot.outlineColor()
                }
            }

            // Left Arm
            Item {
                x: 34
                y: 96
                width: 14
                height: 34
                transformOrigin: Item.Top
                rotation: {
                    if (mascotRoot.isHappy) return 128 + Math.sin(mascotRoot.walkPhase * Math.PI * 2) * 16
                    if (mascotRoot.isJamming) return 70 + mascotRoot.jamAngle
                    if (mascotRoot.isWalking) return -mascotRoot.strideAngle
                    if (mascotRoot.mood === "overloaded") return 34
                    return 16
                }

                Rectangle {
                    x: 2
                    y: 0
                    width: 10
                    height: 26
                    radius: 5
                    color: mascotRoot.outfitColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2.5
                }
                Rectangle {
                    x: 1
                    y: 21
                    width: 12
                    height: 11
                    radius: 5.5
                    color: "#FFF1F2"
                    border.color: mascotRoot.outlineColor()
                    border.width: 2
                }
            }

            // Right Arm
            Item {
                x: 112
                y: 96
                width: 14
                height: 34
                transformOrigin: Item.Top
                rotation: {
                    if (mascotRoot.isHappy) return -128 - Math.sin(mascotRoot.walkPhase * Math.PI * 2) * 16
                    if (mascotRoot.isJamming) return -70 - mascotRoot.jamAngle
                    if (mascotRoot.isWalking) return mascotRoot.strideAngle
                    if (mascotRoot.mood === "overloaded") return -34
                    return -16
                }

                Rectangle {
                    x: 2
                    y: 0
                    width: 10
                    height: 26
                    radius: 5
                    color: mascotRoot.outfitColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2.5
                }
                Rectangle {
                    x: 1
                    y: 21
                    width: 12
                    height: 11
                    radius: 5.5
                    color: "#FFF1F2"
                    border.color: mascotRoot.outlineColor()
                    border.width: 2
                }
            }

            // Compact Chibi Torso / Hoodie
            Rectangle {
                x: 50
                y: 92
                width: 60
                height: 46
                radius: 20
                color: mascotRoot.outfitColor()
                border.color: mascotRoot.outlineColor()
                border.width: 2.5

                Behavior on color { ColorAnimation { duration: 220 } }

                // Collar / Hoodie Ribbon
                Rectangle {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 4
                    width: 24
                    height: 10
                    radius: 5
                    color: "#FFFFFF"
                    opacity: 0.7
                }
            }

            // Halo Accessory
            Rectangle {
                visible: mascotRoot.accessory === "halo"
                anchors.horizontalCenter: parent.horizontalCenter
                y: 4
                width: 48
                height: 12
                radius: 6
                color: "transparent"
                border.color: "#FBBF24"
                border.width: 3
            }

            // Skin-specific Ears / Antennae
            Item {
                visible: mascotRoot.skin === "cat" || mascotRoot.skin === "fox"
                x: 34
                y: 14
                width: 28
                height: 32
                rotation: -16
                Rectangle {
                    anchors.fill: parent
                    radius: mascotRoot.skin === "fox" ? 6 : 12
                    color: mascotRoot.primaryColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2.5
                }
                Rectangle {
                    x: 6; y: 7; width: 14; height: 18; radius: 6
                    color: mascotRoot.accentColor()
                    opacity: 0.55
                }
            }
            Item {
                visible: mascotRoot.skin === "cat" || mascotRoot.skin === "fox"
                x: 98
                y: 14
                width: 28
                height: 32
                rotation: 16
                Rectangle {
                    anchors.fill: parent
                    radius: mascotRoot.skin === "fox" ? 6 : 12
                    color: mascotRoot.primaryColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2.5
                }
                Rectangle {
                    x: 8; y: 7; width: 14; height: 18; radius: 6
                    color: mascotRoot.accentColor()
                    opacity: 0.55
                }
            }

            // Spirit Side Tufts
            Rectangle {
                visible: mascotRoot.skin === "spirit"
                x: 22; y: 42; width: 22; height: 22; radius: 11
                color: mascotRoot.accentColor()
                border.color: mascotRoot.outlineColor()
                border.width: 2.5
            }
            Rectangle {
                visible: mascotRoot.skin === "spirit"
                x: 116; y: 42; width: 22; height: 22; radius: 11
                color: mascotRoot.accentColor()
                border.color: mascotRoot.outlineColor()
                border.width: 2.5
            }

            // Bot Antenna
            Item {
                visible: mascotRoot.skin === "bot"
                anchors.horizontalCenter: parent.horizontalCenter
                y: 6
                width: 14
                height: 22
                Rectangle {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 8; width: 4; height: 14; color: mascotRoot.outlineColor()
                }
                Rectangle {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 0; width: 12; height: 12; radius: 6
                    color: mascotRoot.accentColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2
                }
            }

            // Chibi Head
            Rectangle {
                id: headRect
                x: 32
                y: 24
                width: 96
                height: 78
                radius: 38
                color: mascotRoot.skin === "bot" ? "#E2E8F0" : "#FFF5F7"
                border.color: mascotRoot.outlineColor()
                border.width: 2.5

                // Bangs / Hair Fringe
                Rectangle {
                    x: 8
                    y: -1
                    width: 80
                    height: 26
                    radius: 16
                    color: mascotRoot.primaryColor()
                    border.color: mascotRoot.outlineColor()
                    border.width: 2
                }

                // Headphones Accessory
                Item {
                    visible: mascotRoot.accessory === "headphones"
                    anchors.fill: parent
                    Rectangle {
                        x: -6; y: 24; width: 12; height: 30; radius: 6
                        color: mascotRoot.accentColor()
                        border.color: mascotRoot.outlineColor(); border.width: 2
                    }
                    Rectangle {
                        x: parent.width - 6; y: 24; width: 12; height: 30; radius: 6
                        color: mascotRoot.accentColor()
                        border.color: mascotRoot.outlineColor(); border.width: 2
                    }
                }

                // Bow Accessory
                Item {
                    visible: mascotRoot.accessory === "bow"
                    x: 68; y: 2; width: 24; height: 14
                    Rectangle { x: 0; y: 2; width: 11; height: 10; radius: 4; color: "#F43F5E"; border.color: mascotRoot.outlineColor(); border.width: 1.5 }
                    Rectangle { x: 13; y: 2; width: 11; height: 10; radius: 4; color: "#F43F5E"; border.color: mascotRoot.outlineColor(); border.width: 1.5 }
                    Rectangle { x: 9; y: 4; width: 6; height: 6; radius: 3; color: "#FDA4AF" }
                }

                // Expressive Anime Face Group
                Item {
                    x: mascotRoot.faceShiftX
                    y: 0
                    width: parent.width
                    height: parent.height
                    Behavior on x { NumberAnimation { duration: 160; easing.type: Easing.OutQuad } }

                    // Brows
                    Rectangle {
                        visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "overloaded"
                        x: 20; y: 26; width: 16; height: 3; radius: 1.5
                        rotation: mascotRoot.mood === "focusing" ? 14 : -18
                        color: mascotRoot.outlineColor()
                    }
                    Rectangle {
                        visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "overloaded"
                        x: 60; y: 26; width: 16; height: 3; radius: 1.5
                        rotation: mascotRoot.mood === "focusing" ? -14 : 18
                        color: mascotRoot.outlineColor()
                    }

                    // Left Eye
                    Item {
                        x: 20; y: 31; width: 16; height: 20

                        Rectangle {
                            visible: !mascotRoot.isHappy && mascotRoot.mood !== "overloaded"
                            anchors.centerIn: parent
                            width: 14
                            height: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 3 : (mascotRoot.mood === "focusing" ? 14 : 18)
                            radius: 7
                            color: "#0F172A"

                            Rectangle {
                                visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                                anchors.horizontalCenter: parent.horizontalCenter
                                anchors.bottom: parent.bottom
                                anchors.bottomMargin: 2
                                width: 10; height: 6; radius: 4
                                color: mascotRoot.accentColor()
                                opacity: 0.85
                            }
                            Rectangle {
                                visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                                x: 3; y: 3; width: 5; height: 5; radius: 2.5; color: "#FFFFFF"
                            }
                            Rectangle {
                                visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                                x: 8; y: 9; width: 2.5; height: 2.5; radius: 1.25; color: "#FFFFFF"
                            }
                        }

                        Text {
                            visible: mascotRoot.isHappy
                            anchors.centerIn: parent
                            text: mascotRoot.mood === "petted" ? "◡" : "^"
                            font.pixelSize: 19; font.bold: true; color: mascotRoot.outlineColor()
                        }
                        Text {
                            visible: mascotRoot.mood === "overloaded"
                            anchors.centerIn: parent
                            text: ">"
                            font.pixelSize: 17; font.bold: true; color: mascotRoot.outlineColor()
                        }
                    }

                    // Right Eye
                    Item {
                        x: 60; y: 31; width: 16; height: 20

                        Rectangle {
                            visible: !mascotRoot.isHappy && mascotRoot.mood !== "overloaded" && mascotRoot.mood !== "jamming"
                            anchors.centerIn: parent
                            width: 14
                            height: (mascotRoot.blinking || mascotRoot.mood === "sleeping") ? 3 : (mascotRoot.mood === "focusing" ? 14 : 18)
                            radius: 7
                            color: "#0F172A"

                            Rectangle {
                                visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                                anchors.horizontalCenter: parent.horizontalCenter
                                anchors.bottom: parent.bottom
                                anchors.bottomMargin: 2
                                width: 10; height: 6; radius: 4
                                color: mascotRoot.accentColor()
                                opacity: 0.85
                            }
                            Rectangle {
                                visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                                x: 3; y: 3; width: 5; height: 5; radius: 2.5; color: "#FFFFFF"
                            }
                            Rectangle {
                                visible: !mascotRoot.blinking && mascotRoot.mood !== "sleeping"
                                x: 8; y: 9; width: 2.5; height: 2.5; radius: 1.25; color: "#FFFFFF"
                            }
                        }

                        Text {
                            visible: mascotRoot.mood === "jamming" || mascotRoot.mood === "petted"
                            anchors.centerIn: parent
                            text: "◡"
                            font.pixelSize: 19; font.bold: true; color: mascotRoot.outlineColor()
                        }
                        Text {
                            visible: mascotRoot.mood === "happy"
                            anchors.centerIn: parent
                            text: "^"
                            font.pixelSize: 19; font.bold: true; color: mascotRoot.outlineColor()
                        }
                        Text {
                            visible: mascotRoot.mood === "overloaded"
                            anchors.centerIn: parent
                            text: "<"
                            font.pixelSize: 17; font.bold: true; color: mascotRoot.outlineColor()
                        }
                    }

                    // Glasses Accessory
                    Item {
                        visible: mascotRoot.accessory === "glasses"
                        anchors.fill: parent
                        Rectangle { x: 16; y: 29; width: 24; height: 22; radius: 11; color: "transparent"; border.color: "#334155"; border.width: 2 }
                        Rectangle { x: 56; y: 29; width: 24; height: 22; radius: 11; color: "transparent"; border.color: "#334155"; border.width: 2 }
                        Rectangle { x: 40; y: 38; width: 16; height: 2; color: "#334155" }
                    }

                    // Rosy Cheeks
                    Rectangle { x: 13; y: 49; width: 12; height: 6; radius: 3; color: "#FB7185"; opacity: mascotRoot.isHappy ? 0.85 : 0.45 }
                    Rectangle { x: 71; y: 49; width: 12; height: 6; radius: 3; color: "#FB7185"; opacity: mascotRoot.isHappy ? 0.85 : 0.45 }

                    // Mouth
                    Item {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 52
                        width: 24
                        height: 14

                        Text {
                            visible: mascotRoot.mood === "idle" || mascotRoot.mood === "walking" || mascotRoot.mood === "break_time"
                            anchors.centerIn: parent
                            text: "◡"
                            font.pixelSize: 14; font.bold: true; color: mascotRoot.outlineColor()
                        }
                        Text {
                            visible: mascotRoot.mood === "happy" || mascotRoot.mood === "petted"
                            anchors.centerIn: parent
                            text: mascotRoot.mood === "petted" ? "ω" : "▽"
                            font.pixelSize: 14; font.bold: true; color: mascotRoot.outlineColor()
                        }
                        Rectangle {
                            visible: mascotRoot.mood === "jamming"
                            anchors.centerIn: parent
                            width: 8; height: 8; radius: 4; color: mascotRoot.outlineColor()
                        }
                        Rectangle {
                            visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "sleeping" || mascotRoot.mood === "overloaded"
                            anchors.centerIn: parent
                            width: mascotRoot.mood === "sleeping" ? 6 : 11
                            height: mascotRoot.mood === "overloaded" ? 6 : 3
                            radius: 2
                            color: mascotRoot.outlineColor()
                        }
                    }
                }
            }

            // Status Badge
            Rectangle {
                visible: mascotRoot.mood === "focusing" || mascotRoot.mood === "jamming" || mascotRoot.mood === "overloaded" || mascotRoot.mood === "sleeping" || mascotRoot.mood === "petted"
                x: 118
                y: 12
                width: 24
                height: 24
                radius: 12
                color: "#0F172A"
                border.color: "#E2E8F0"
                border.width: 1.5

                Text {
                    anchors.centerIn: parent
                    color: mascotRoot.mood === "petted" ? "#FB7185" : "#F8FAFC"
                    font.pixelSize: 12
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
}
