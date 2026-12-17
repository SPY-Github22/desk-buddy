# DeskBuddy

A lightweight, transparent, always-on-top desktop companion for **KDE Plasma 6 (Wayland)** built with **Python 3 + PySide6 + QML6**.

## Features
- **Animated Vector Mascot**: Procedural QML character with idle breathing, blinking, squash-and-stretch click/poke reactions, pet/hover purr states, and smooth Wayland dragging (`Window.startSystemMove()`).
- **Focus & Productivity Buddy**: Built-in Pomodoro timer (25m focus / 5m short break / 15m long break) with native `org.freedesktop.Notifications` alerts.
- **Context Awareness**:
  - **MPRIS2 Music**: Reacts when media is playing over `org.mpris.MediaPlayer2.*` D-Bus.
  - **System Load**: Monitors `/proc/stat` and `/proc/meminfo` for sustained high CPU/RAM load.
- **System Tray & Emergency Controls**: Tray menu for Show/Hide, Start/Pause Focus, Mute Reactions, and Quit, plus a D-Bus `toggle()` endpoint (`org.deskbuddy.Companion`).

## Requirements
- Python 3.10+ (tested on 3.14)
- `PySide6` (tested on 6.12.1) with QtQuick & QtDBus

## Quick Start
```bash
PYTHONPATH=src python3 -m desk_buddy.app
```

## KDE Plasma 6 Wayland Tips
- **Keep Above Others**: Wayland compositors may not honor `WindowStaysOnTopHint` for normal windows. Add a KWin Window Rule (`Window class (application): desk-buddy` -> `Keep above others: Force`) in **System Settings -> Window Management -> Window Rules**.
- **Global Toggle Hotkey**: Bind a custom shortcut in **System Settings -> Shortcuts** to:
  ```bash
  qdbus6 org.deskbuddy.Companion /Companion toggle
  ```

## Verification
```bash
python3 -m py_compile $(find src tests -name '*.py')
qmllint src/desk_buddy/qml/*.qml
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
