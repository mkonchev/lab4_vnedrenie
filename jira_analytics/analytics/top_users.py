# -*- coding: utf-8 -*-
"""Отчёт 4: топ-30 пользователей по количеству задач (исполнитель + автор)."""
import os
from collections import Counter

import matplotlib.pyplot as plt

from .plotting import ACCENT, style_axes

TOP_SIZE = 30


def user_task_counts(issues):
    """Количество задач пользователя как исполнителя или автора.

    :param issues: список Issue
    :return: Counter {имя пользователя: количество задач}
    """
    counter = Counter()
    for issue in issues:
        for user in (issue.assignee, issue.reporter):
            if user:
                counter[user] += 1
    return counter


def top_users(issues, size=TOP_SIZE):
    """Отобрать size пользователей с максимальным количеством задач.

    :param issues: список Issue
    :param size: размер выборки (по умолчанию 30)
    :return: список (имя, количество), отсортированный по убыванию
    """
    return user_task_counts(issues).most_common(size)


def plot_top_users(issues, output_dir, size=TOP_SIZE):
    """Построить горизонтальный график топ-пользователей.

    :param issues: список Issue
    :param output_dir: каталог сохранения
    :param size: число пользователей
    :return: путь к PNG
    """
    top = top_users(issues, size)
    names = [name for name, _ in top][::-1]
    counts = [count for _, count in top][::-1]
    fig, ax = plt.subplots(figsize=(9, 11))
    ax.barh(names, counts, color=ACCENT)
    style_axes(ax, "Топ-%d пользователей по количеству задач" % len(top),
               "Количество задач", "Пользователь")
    fig.tight_layout()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "04_top_users.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
