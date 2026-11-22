# -*- coding: utf-8 -*-
"""Юнит-тесты расчёта длительности задач (отчёты 1 и 2)."""
import unittest
from datetime import datetime, timedelta

from jira_analytics.analytics.duration import (bin_label, duration_days,
                                               open_duration_histogram,
                                               state_durations,
                                               state_duration_histograms)
from jira_analytics.models import Issue


def make_issue(key, created, resolved, history=None):
    """Собрать тестовую задачу с минимальным набором полей."""
    return Issue(key=key, created=created, resolved=resolved, priority="Major",
                 assignee="Иванов И.", reporter="Петров П.", time_spent=0,
                 status_history=history or [])


class TestBinLabel(unittest.TestCase):
    """Проверка разбиения длительности на бины."""

    def test_bin_boundaries(self):
        self.assertEqual(bin_label(0.5), "0–1")
        self.assertEqual(bin_label(2), "1–3")
        self.assertEqual(bin_label(400), "366+")

    def test_negative_clamped_to_zero(self):
        self.assertEqual(bin_label(-5), "0–1")


class TestOpenDuration(unittest.TestCase):
    """Проверка гистограммы времени в открытом состоянии."""

    def test_only_closed_issues_counted(self):
        base = datetime(2024, 1, 1)
        issues = [
            make_issue("A-1", base, base + timedelta(days=2)),      # бин 1–3
            make_issue("A-2", base, None),                          # открытая — не считается
        ]
        histogram = open_duration_histogram(issues)
        self.assertEqual(histogram["1–3"], 1)
        self.assertEqual(sum(histogram.values()), 1)

    def test_duration_days_computed(self):
        base = datetime(2024, 1, 1)
        issue = make_issue("A-3", base, base + timedelta(days=10, hours=12))
        self.assertAlmostEqual(duration_days(issue), 10.5)


class TestStateDurations(unittest.TestCase):
    """Проверка расчёта времени по состояниям из истории статусов."""

    def test_two_states_sum(self):
        base = datetime(2024, 1, 1)
        history = [(base, "Open"), (base + timedelta(days=2), "In Progress")]
        issue = make_issue("A-4", base, base + timedelta(days=5), history)
        durations = state_durations(issue)
        self.assertAlmostEqual(durations["Open"], 2.0)
        self.assertAlmostEqual(durations["In Progress"], 3.0)

    def test_empty_history_returns_empty(self):
        issue = make_issue("A-5", datetime(2024, 1, 1), datetime(2024, 1, 3))
        self.assertEqual(state_durations(issue), {})

    def test_state_histogram_groups_by_state(self):
        base = datetime(2024, 1, 1)
        h1 = [(base, "Open"), (base + timedelta(days=1), "In Progress")]
        h2 = [(base, "Open"), (base + timedelta(days=6), "In Progress")]
        issues = [make_issue("A-6", base, base + timedelta(days=3), h1),
                  make_issue("A-7", base, base + timedelta(days=7), h2)]
        result = state_duration_histograms(issues)
        self.assertEqual(result["Open"]["1–3"], 1)
        self.assertEqual(result["Open"]["3–7"], 1)


if __name__ == "__main__":
    unittest.main()
