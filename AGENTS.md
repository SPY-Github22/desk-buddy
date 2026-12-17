# DeskBuddy

Transparent, always-on-top PySide6/QML6 desktop companion for KDE Plasma 6 Wayland with mood state machine, Pomodoro focus timer, and D-Bus context awareness.

## Where things live

| Path | What it holds |
|---|---|
| [CONTEXT.md](CONTEXT.md) | Architecture, inputs, outputs, and verification checks |
| [README.md](README.md) | Setup, run command, and KDE Wayland tips |
| `src/desk_buddy/core/` | Pure-Python/QtCore state machine, focus timer, and quips |
| `src/desk_buddy/system/` | `/proc` monitor, MPRIS2 D-Bus watcher, notifications, tray & D-Bus service |
| `src/desk_buddy/qml/` | QML6 transparent overlay, procedural mascot, speech bubble, focus pill |
| `tests/` | `unittest` suite for core logic and system parsers |

## Route by task

| If | Go to | Then stop at |
|---|---|---|
| Editing state, timer, or quips | `src/desk_buddy/core/` | `python3 -m unittest discover -s tests -v` |
| Editing OS/D-Bus watchers | `src/desk_buddy/system/` | `python3 -m py_compile` + `unittest` |
| Editing QML UI or bridge | `src/desk_buddy/qml/` | `qmllint src/desk_buddy/qml/*.qml` |
