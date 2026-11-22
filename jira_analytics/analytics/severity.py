# -*- coding: utf-8 -*-
"""Отчёт 6: распределение задач по степени серьёзности (приоритету)."""
import os
from collections import Counter

import matplotlib.pyplot as plt

from .plotting import ACCENT, ACCENT2, style_axes

ORDER = ["Blocker", "Critical", "Major", "Minor", "Trivial", "Undefined"]


def severity_counts(issues):
    """Количество задач по каждому приоритету.

    :param issues: список Issue
    :return: Counter {приоритет: количество задач}
    """
    counter = Counter(issue.priority for issue in issues)
    for name in ORDER:
        counter.setdefault(name, 0)
    return counter


def plot_severity(issues, output_dir):
    """Построить график количества задач по степени серьёзности.

    :param issues: список Issue
    :param output_dir: каталог сохранения
    :return: путь к PNG
    """
    counts = severity_counts(issues)
    names = [name for name in ORDER if counts.get(name)]
    values = [counts[name] for name in names]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar(names, values, color=[ACCENT2 if n in ("Blocker", "Critical") else ACCENT for n in names])
    style_axes(ax, "Количество задач по степени серьёзности",
               "Приоритет", "Количество задач")
    fig.tight_layout()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "06_severity.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
