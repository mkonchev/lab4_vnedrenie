# -*- coding: utf-8 -*-
"""Сборка дистрибутива jira-analytics: исходники + тесты + конфиг → ZIP в dist/."""
import os
import shutil
import zipfile

from jira_analytics import __version__

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
NAME = "jira-analytics-%s" % __version__

INCLUDE = [
    "jira_analytics",
    "tests",
    "config.json",
    "requirements.txt",
    "README.md",
    "run.bat",
    "run.sh",
]


def build():
    """Собрать дистрибутив в dist/<NAME>.zip."""
    shutil.rmtree(DIST, ignore_errors=True)
    os.makedirs(DIST, exist_ok=True)
    archive = os.path.join(DIST, NAME + ".zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in INCLUDE:
            full = os.path.join(ROOT, item)
            if os.path.isdir(full):
                for dirpath, _, filenames in os.walk(full):
                    for filename in filenames:
                        if filename.endswith(".pyc") or "__pycache__" in dirpath:
                            continue
                        zf.write(os.path.join(dirpath, filename),
                                 os.path.join(NAME, os.path.relpath(os.path.join(dirpath, filename), ROOT)))
            elif os.path.isfile(full):
                zf.write(full, os.path.join(NAME, item))
    print("Собран дистрибутив: %s" % archive)
    return archive


if __name__ == "__main__":
    build()
