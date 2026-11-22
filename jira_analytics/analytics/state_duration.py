# -*- coding: utf-8 -*-
"""Отчёт 2: диаграммы распределения времени по состояниям задачи."""
import os

import matplotlib.pyplot as plt

from .duration import bin_sort_key, state_duration_histograms
from .plotting import ACCENT, style_axes


def plot_state_durations(issues, output_dir):
    """Построить для каждого состояния отдельную диаграмму времени в нём.

    :param issues: список Issue
    :param output_dir: каталог сохранения
    :return: список путей PNG (по одному на состояние)
    """
    histograms = state_duration_histograms(issues)
    os.makedirs(output_dir, exist_ok=True)
    paths = []
    for index, (state, histogram) in enumerate(sorted(histograms.items()), start=1):
        labels = sorted(histogram, key=bin_sort_key)
        counts = [histogram[label] for label in labels]
        fig, ax = plt.subplots(figsize=(9, 4.2))
        ax.bar(labels, counts, color=ACCENT)
        style_axes(ax, "Время задач в состоянии «%s»" % state,
                   "Время, дней", "Количество задач")
        fig.tight_layout()
        path = os.path.join(output_dir, "02_state_%d_%s.png" % (index, state.replace(" ", "_")))
        fig.savefig(path, dpi=150)
        plt.close(fig)
        paths.append(path)
    return paths
