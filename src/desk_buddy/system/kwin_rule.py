"""Idempotent KWin Window Rule helper for keeping DeskBuddy above all windows on Wayland."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess

RULE_ID = "desk-buddy"


def _kwinrulesrc_path() -> Path:
    return Path.home() / ".config" / "kwinrulesrc"


def is_kwin_rule_installed() -> bool:
    """Return True if the DeskBuddy KWin rule is present in ~/.config/kwinrulesrc."""
    cfg = _kwinrulesrc_path()
    if not cfg.exists():
        return False
    try:
        text = cfg.read_text(encoding="utf-8")
    except OSError:
        return False
    return f"[{RULE_ID}]" in text


def _read_rules_list(cfg: Path) -> list[str]:
    if not cfg.exists():
        return []
    for line in cfg.read_text(encoding="utf-8").splitlines():
        if line.startswith("rules="):
            raw = line.split("=", 1)[1].strip()
            return [r for r in raw.split(",") if r]
    return []


def _reconfigure_kwin() -> None:
    qdbus = shutil.which("qdbus6") or shutil.which("qdbus")
    if qdbus:
        subprocess.run(
            [qdbus, "org.kde.KWin", "/KWin", "reconfigure"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )


def install_kwin_above_rule() -> bool:
    """Install or update the KWin 'Keep above others: Force' rule for desk-buddy."""
    kwrite = shutil.which("kwriteconfig6")
    if not kwrite:
        return False

    cfg = _kwinrulesrc_path()
    rules = _read_rules_list(cfg)
    if RULE_ID not in rules:
        rules.append(RULE_ID)

    entries = [
        ("General", "count", str(len(rules))),
        ("General", "rules", ",".join(rules)),
        (RULE_ID, "Description", "DeskBuddy Always On Top"),
        (RULE_ID, "above", "true"),
        (RULE_ID, "aboverule", "2"),
        (RULE_ID, "skiptaskbar", "true"),
        (RULE_ID, "skiptaskbarrule", "2"),
        (RULE_ID, "skipswitcher", "true"),
        (RULE_ID, "skipswitcherrule", "2"),
        (RULE_ID, "wmclass", "desk-buddy"),
        (RULE_ID, "wmclassmatch", "1"),
    ]
    for group, key, value in entries:
        subprocess.run(
            [kwrite, "--file", "kwinrulesrc", "--group", group, "--key", key, value],
            check=True,
        )

    _reconfigure_kwin()
    return True


def remove_kwin_above_rule() -> bool:
    """Remove the DeskBuddy KWin rule from ~/.config/kwinrulesrc."""
    kwrite = shutil.which("kwriteconfig6")
    if not kwrite:
        return False

    cfg = _kwinrulesrc_path()
    rules = [r for r in _read_rules_list(cfg) if r != RULE_ID]
    subprocess.run(
        [kwrite, "--file", "kwinrulesrc", "--group", "General", "--key", "count", str(len(rules))],
        check=True,
    )
    subprocess.run(
        [kwrite, "--file", "kwinrulesrc", "--group", "General", "--key", "rules", ",".join(rules)],
        check=True,
    )
    for key in (
        "Description",
        "above",
        "aboverule",
        "skiptaskbar",
        "skiptaskbarrule",
        "skipswitcher",
        "skipswitcherrule",
        "wmclass",
        "wmclassmatch",
    ):
        subprocess.run(
            [kwrite, "--file", "kwinrulesrc", "--group", RULE_ID, "--key", key, "--delete"],
            check=False,
        )

    _reconfigure_kwin()
    return True
