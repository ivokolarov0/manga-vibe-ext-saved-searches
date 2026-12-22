"""Test setup for this plugin: runs the MangaVibe app with the plugin installed, like a real install.

The app is found next to this repo (../manga-vibe), or wherever MANGAVIBE_DIR points. Run the tests
with the app's Python, which has its packages:

    ..\\manga-vibe\\.venv\\Scripts\\python -m pytest        (Windows)
    ../manga-vibe/.venv/bin/python -m pytest              (Linux/macOS)

It uses the app's own test setup (tests/conftest.py: a temporary data folder and a small generated
library). The plugin (the repo's folder with an __init__.py) is copied into that data folder's plugins/
folder before the app starts, so the app imports it exactly as an owner installs it.
"""

import os
import shutil
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
PLUGIN = next(REPO.glob("[a-z]*/__init__.py")).parent  # the plugin folder, as it is installed
APP = Path(os.environ.get("MANGAVIBE_DIR") or REPO.parent / "manga-vibe").resolve()
if not (APP / "app" / "main.py").exists():
    raise RuntimeError(f"MangaVibe not found at {APP}. Set MANGAVIBE_DIR to its checkout.")
sys.path.insert(0, str(APP))

from tests.conftest import TMP, client, languages  # noqa: E402,F401  (the app's: sets DATA_DIR to TMP / "data")

shutil.copytree(PLUGIN, TMP / "data" / "plugins" / PLUGIN.name, ignore=shutil.ignore_patterns("__pycache__"))


class Installed:
    """The plugin's module as the app has it loaded now, or one of its own (`Installed("store")`). The app loads
    it under a name of its own, and anew on every reload, so it's looked up each time it's used: a test can keep
    this at its top and monkeypatch it like the module."""

    def __init__(self, module: str = "") -> None:
        object.__setattr__(self, "_name", f"mangavibe_plugin_{PLUGIN.name}" + (f".{module}" if module else ""))

    def _module(self) -> Any:
        if self._name not in sys.modules:  # before the first test that starts the app
            from app.plugins import manager

            manager.load()
        return sys.modules[self._name]

    def __getattr__(self, name: str) -> Any:
        return getattr(self._module(), name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(self._module(), name, value)

    def __delattr__(self, name: str) -> None:
        delattr(self._module(), name)
