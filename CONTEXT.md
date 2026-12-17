# DeskBuddy — Context & Rules

One job: provide a responsive, non-intrusive animated desktop companion and focus buddy on KDE Plasma 6 Wayland without external AI or sprite dependencies.

## Inputs
- Runtime: Python 3.14, PySide6 6.12.1 (`QtCore`, `QtWidgets`, `QtQuick`, `QtDBus`).
- OS interfaces: `/proc/stat`, `/proc/meminfo`, `org.mpris.MediaPlayer2.*`, `org.freedesktop.Notifications`.

Do NOT load: `__pycache__/`, `.venv/`, or unrelated `/home/sudpy/Projects/*` directories.

## Process
1. Keep core logic (`core/`) decoupled from QML (`qml/`) and D-Bus (`system/`) so all state transitions, timers, and parsers remain unit-testable headlessly.
2. Validate every Python edit with `py_compile` and `unittest`, and every QML edit with `qmllint`.

## Outputs
- Runnable module: `PYTHONPATH=src python3 -m desk_buddy.app`
- D-Bus service: `org.deskbuddy.Companion` at `/Companion`

## Check
```bash
python3 -m py_compile $(find src tests -name '*.py') && qmllint src/desk_buddy/qml/*.qml && PYTHONPATH=src python3 -m unittest discover -s tests -v
```
All checks must pass with 0 errors.
