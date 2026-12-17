import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: win
    width: 440
    height: 540
    visible: false
    title: "Customize DeskBuddy"
    color: "#0F172A"

    readonly property var skins: ["cat", "fox", "spirit", "bot"]
    readonly property var themes: ["sakura", "mint", "lavender", "sky", "sunset"]
    readonly property var accessories: ["none", "headphones", "glasses", "bow", "halo"]
    readonly property var moveModes: ["wander", "bottom_patrol", "sit"]

    function syncFromBridge() {
        skinBox.currentIndex = Math.max(0, skins.indexOf(buddy.skin))
        themeBox.currentIndex = Math.max(0, themes.indexOf(buddy.theme))
        accBox.currentIndex = Math.max(0, accessories.indexOf(buddy.accessory))
        scaleSlider.value = buddy.buddyScale
        modeBox.currentIndex = Math.max(0, moveModes.indexOf(buddy.moveMode))
        speedSlider.value = buddy.walkSpeed
        bubblesCheck.checked = buddy.bubblesEnabled
        quipsEdit.text = buddy.customQuipsText
        focusSpin.value = buddy.focusMinutes
        shortSpin.value = buddy.shortBreakMinutes
        longSpin.value = buddy.longBreakMinutes
        waterSpin.value = buddy.hydrationMinutes
        cpuSpin.value = Math.round(buddy.cpuThreshold)
        memSpin.value = Math.round(buddy.memThreshold)
    }

    onVisibleChanged: {
        if (visible) syncFromBridge()
    }

    ScrollView {
        anchors.fill: parent
        anchors.margins: 16
        contentWidth: availableWidth

        ColumnLayout {
            width: parent.width
            spacing: 12

            Label {
                text: "Appearance"
                color: "#38BDF8"
                font.pixelSize: 15
                font.bold: true
            }

            GridLayout {
                columns: 2
                columnSpacing: 12
                rowSpacing: 8
                Layout.fillWidth: true

                Label { text: "Character Skin"; color: "#E2E8F0" }
                ComboBox { id: skinBox; Layout.fillWidth: true; model: win.skins }

                Label { text: "Color Theme"; color: "#E2E8F0" }
                ComboBox { id: themeBox; Layout.fillWidth: true; model: win.themes }

                Label { text: "Accessory"; color: "#E2E8F0" }
                ComboBox { id: accBox; Layout.fillWidth: true; model: win.accessories }

                Label { text: "Size (" + scaleSlider.value.toFixed(2) + "x)"; color: "#E2E8F0" }
                Slider { id: scaleSlider; Layout.fillWidth: true; from: 0.75; to: 1.5; stepSize: 0.05 }
            }

            Rectangle { Layout.fillWidth: true; height: 1; color: "#334155" }

            Label {
                text: "Behavior & Speech"
                color: "#38BDF8"
                font.pixelSize: 15
                font.bold: true
            }

            GridLayout {
                columns: 2
                columnSpacing: 12
                rowSpacing: 8
                Layout.fillWidth: true

                Label { text: "Movement Mode"; color: "#E2E8F0" }
                ComboBox { id: modeBox; Layout.fillWidth: true; model: win.moveModes }

                Label { text: "Walk Speed (" + Math.round(speedSlider.value) + " px/s)"; color: "#E2E8F0" }
                Slider { id: speedSlider; Layout.fillWidth: true; from: 20; to: 150; stepSize: 5 }
            }

            CheckBox {
                id: bubblesCheck
                text: "Show Speech Bubbles"
                palette.windowText: "#E2E8F0"
            }

            Label { text: "Custom Quips (one per line, optional)"; color: "#94A3B8"; font.pixelSize: 12 }
            TextArea {
                id: quipsEdit
                Layout.fillWidth: true
                Layout.preferredHeight: 68
                placeholderText: "Leave empty for built-in quips..."
                color: "#F8FAFC"
                background: Rectangle { radius: 6; color: "#1E293B"; border.color: "#334155" }
            }

            Rectangle { Layout.fillWidth: true; height: 1; color: "#334155" }

            Label {
                text: "Timers & System Alerts"
                color: "#38BDF8"
                font.pixelSize: 15
                font.bold: true
            }

            GridLayout {
                columns: 2
                columnSpacing: 12
                rowSpacing: 8
                Layout.fillWidth: true

                Label { text: "Focus (min)"; color: "#E2E8F0" }
                SpinBox { id: focusSpin; from: 1; to: 120 }

                Label { text: "Short Break (min)"; color: "#E2E8F0" }
                SpinBox { id: shortSpin; from: 1; to: 60 }

                Label { text: "Long Break (min)"; color: "#E2E8F0" }
                SpinBox { id: longSpin; from: 1; to: 90 }

                Label { text: "Water Reminder (min, 0=off)"; color: "#E2E8F0" }
                SpinBox { id: waterSpin; from: 0; to: 240 }

                Label { text: "CPU Overload (%)"; color: "#E2E8F0" }
                SpinBox { id: cpuSpin; from: 30; to: 99 }

                Label { text: "RAM Overload (%)"; color: "#E2E8F0" }
                SpinBox { id: memSpin; from: 30; to: 99 }
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.topMargin: 8
                spacing: 10
                Item { Layout.fillWidth: true }
                Button {
                    text: "Close"
                    onClicked: win.visible = false
                }
                Button {
                    text: "Apply & Save"
                    highlighted: true
                    onClicked: {
                        buddy.applySettings(
                            win.skins[skinBox.currentIndex],
                            win.themes[themeBox.currentIndex],
                            win.accessories[accBox.currentIndex],
                            scaleSlider.value,
                            win.moveModes[modeBox.currentIndex],
                            speedSlider.value,
                            bubblesCheck.checked,
                            quipsEdit.text,
                            focusSpin.value,
                            shortSpin.value,
                            longSpin.value,
                            waterSpin.value,
                            cpuSpin.value,
                            memSpin.value
                        )
                    }
                }
            }
        }
    }
}
