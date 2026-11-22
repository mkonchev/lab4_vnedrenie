# -*- coding: utf-8 -*-
"""Общий стиль графиков."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ACCENT = "#2980b9"
ACCENT2 = "#c0392b"
plt.rcParams["font.family"] = "DejaVu Sans"


def style_axes(ax, title, xlabel, ylabel):
    """Применить единое оформление осей и подписей графика."""
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.3)
