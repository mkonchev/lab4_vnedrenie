# -*- coding: utf-8 -*-
"""Отчёт 3: количество заведённых и закрытых задач в день + накопительный итог."""
import os
from collections import Counter
from datetime import datetime, timedelta

import matplotlib.pyplot as plt

from .plotting import ACCENT, ACCENT2, style_axes


def created_closed_per_day(issues):
    """Число созданных и закрытых задач по календарным дням.

    :param issues: список Issue
    :return: (сортированный список дат, Counter созданных, Counter закрытых)
    """
    created = Counter()
    closed = Counter()
    for issue in issues:
        created[issue.created.date()] += 1
        if issue.resolved:
            closed[issue.resolved.date()] += 1
    days = sorted(set(created) | set(closed))
    return days, created, closed


def cumulative_sums(values):
    """Накопительные суммы последовательности чисел.

    :param values: список чисел
    :return: список накопительных сумм той же длины
    """
    total, result = 0, []
    for value in values:
        total += value
        result.append(total)
    return result


def plot_created_closed(issues, output_dir):
    """Построить график задач в день и накопительного итога.

    :param issues: список Issue
    :param output_dir: каталог сохранения
    :return: путь к PNG
    """
    days, created, closed = created_closed_per_day(issues)
    created_counts = [created.get(day, 0) for day in days]
    closed_counts = [closed.get(day, 0) for day in days]
    created_cumulative = cumulative_sums(created_counts)
    closed_cumulative = cumulative_sums(closed_counts)

    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.plot(days, created_counts, color=ACCENT, lw=1.2, label="Создано за день")
    ax.plot(days, closed_counts, color=ACCENT2, lw=1.2, label="Закрыто за день")
    ax.plot(days, created_cumulative, color=ACCENT, lw=2.0, ls="--", label="Создано, накопительный итог")
    ax.plot(days, closed_cumulative, color=ACCENT2, lw=2.0, ls="--", label="Закрыто, накопительный итог")
    style_axes(ax, "Заведённые и закрытые задачи по дням", "Календарные дни", "Количество задач")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "03_created_closed_daily.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
