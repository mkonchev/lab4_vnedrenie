# -*- coding: utf-8 -*-
"""Отчёт 5: гистограмма залогированного времени пользователями."""
import os
from collections import Counter

import matplotlib.pyplot as plt

from .plotting import ACCENT, style_axes

HOUR = 3600
BIN_LABELS = ["0", "1–2", "3–8", "9–16", "17–40", "40+"]
BIN_BOUNDS = [0, 1, 3, 9, 17, 41]  # нижние границы бинов в часах


def logged_time_bins(hours):
    """Определить бин для длительности в часах.

    :param hours: длительность в часах (float >= 0)
    :return: подпись бина из BIN_LABELS
    """
    if hours < 0:
        raise ValueError("Длительность не может быть отрицательной: %s" % hours)
    label = BIN_LABELS[-1]
    for i in range(len(BIN_BOUNDS) - 1, -1, -1):
        if hours >= BIN_BOUNDS[i]:
            label = BIN_LABELS[i]
            break
    return label


def logged_time_histogram(issues):
    """Распределение закрытых задач по залогированному времени.

    :param issues: список Issue (учитываются задачи с timespent > 0)
    :return: Counter {подпись бина: количество задач}
    """
    counter = Counter()
    for issue in issues:
        if issue.resolved and issue.time_spent > 0:
            hours = issue.time_spent / HOUR
            counter[logged_time_bins(hours)] += 1
    return counter


def plot_logged_time(issues, output_dir):
    """Построить гистограмму затраченного на задачи времени.

    :param issues: список Issue
    :param output_dir: каталог сохранения
    :return: путь к PNG
    """
    histogram = logged_time_histogram(issues)
    labels = [label for label in BIN_LABELS if label in histogram]
    counts = [histogram[label] for label in labels]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar(labels, counts, color=ACCENT)
    style_axes(ax, "Залогированное время на закрытые задачи",
               "Время, часов", "Количество задач")
    fig.tight_layout()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "05_logged_time.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
