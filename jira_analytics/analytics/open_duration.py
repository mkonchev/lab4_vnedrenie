# -*- coding: utf-8 -*-
"""Отчёт 1: гистограмма времени задачи в открытом состоянии."""
import os

import matplotlib.pyplot as plt

from .duration import bin_sort_key, open_duration_histogram
from .plotting import ACCENT, style_axes


def plot_open_duration(issues, output_dir):
    """Построить PNG-гистограмму времени в открытом состоянии (закрытые задачи).

    :param issues: список Issue
    :param output_dir: каталог для сохранения изображения
    :return: путь к сохранённому файлу
    """
    histogram = open_duration_histogram(issues)
    labels = sorted(histogram, key=bin_sort_key)
    counts = [histogram[label] for label in labels]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar(labels, counts, color=ACCENT)
    style_axes(ax, "Время задачи в открытом состоянии (создание → закрытие)",
               "Время, дней", "Количество задач")
    fig.tight_layout()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "01_open_duration.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
