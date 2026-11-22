# -*- coding: utf-8 -*-
"""Общие вычисления длительности и разбиение на интервалы (бины)."""
from collections import Counter

# Границы бинов в днях: [0,1), [1,3), [3,7), [7,14), [14,31), [31,91), [91,182), [182,366), [366, +inf)
BIN_EDGES = [0, 1, 3, 7, 14, 31, 91, 182, 366]


def bin_sort_key(label):
    """Ключ сортировки бинов: числовое значение нижней границы.

    :param label: подпись бина («0–1», «31–91», «366+»)
    :return: float нижней границы
    """
    if label.endswith("+"):
        return float(label[:-1])
    return float(label.split("–")[0])


def bin_label(days):
    """Вернуть подпись бина для длительности в днях.

    :param days: длительность в днях (float)
    :return: строка вида «0–1», «1–3», …, «366+»
    """
    days = max(days, 0.0)
    for i in range(len(BIN_EDGES) - 1):
        if days < BIN_EDGES[i + 1]:
            return "%g–%g" % (BIN_EDGES[i], BIN_EDGES[i + 1])
    return "366+"


def duration_days(issue):
    """Сколько дней задача провела в открытом состоянии (создание → закрытие).

    :param issue: Issue
    :return: число дней (float)
    """
    end = issue.resolved or issue.created
    return max((end - issue.created).total_seconds() / 86400.0, 0.0)


def open_duration_histogram(issues):
    """Распределение закрытых задач по времени в открытом состоянии.

    :param issues: список Issue (только закрытые учитываются)
    :return: Counter {подпись бина: количество задач}
    """
    counter = Counter()
    for issue in issues:
        if issue.resolved:
            counter[bin_label(duration_days(issue))] += 1
    return counter


def state_durations(issue):
    """Суммарное время (в днях) задачи в каждом статусе по истории changelog.

    :param issue: Issue с заполненной status_history
    :return: словарь {статус: дней}
    """
    durations = {}
    if not issue.status_history:
        return durations
    end = issue.resolved or issue.status_history[-1][0]
    for i, (moment, state) in enumerate(issue.status_history):
        next_moment = issue.status_history[i + 1][0] if i + 1 < len(issue.status_history) else end
        days = max((next_moment - moment).total_seconds() / 86400.0, 0.0)
        durations[state] = durations.get(state, 0.0) + days
    return durations


def state_duration_histograms(issues):
    """Распределения времени по состояниям для закрытых задач.

    :param issues: список Issue
    :return: словарь {статус: Counter {подпись бина: количество}}
    """
    result = {}
    for issue in issues:
        if not issue.resolved:
            continue
        for state, days in state_durations(issue).items():
            result.setdefault(state, Counter())[bin_label(days)] += 1
    return result
