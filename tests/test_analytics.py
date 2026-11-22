# -*- coding: utf-8 -*-
"""Юнит-тесты топ-пользователей, залогированного времени и серьёзности."""
import unittest

from jira_analytics.analytics.logged_time import logged_time_bins, logged_time_histogram
from jira_analytics.analytics.severity import severity_counts
from jira_analytics.analytics.top_users import top_users, user_task_counts
from jira_analytics.models import Issue

HOUR = 3600


def make_issue(key, assignee=None, reporter=None, time_spent=0, priority="Major"):
    """Собрать тестовую задачу."""
    from datetime import datetime
    return Issue(key=key, created=datetime(2024, 1, 1), resolved=datetime(2024, 1, 5),
                 priority=priority, assignee=assignee, reporter=reporter,
                 time_spent=time_spent, status_history=[])


class TestTopUsers(unittest.TestCase):
    """Проверка подсчёта задач по пользователям."""

    def test_assignee_and_reporter_both_counted(self):
        issues = [make_issue("C-1", assignee="А", reporter="Б"),
                  make_issue("C-2", assignee="А")]
        counts = user_task_counts(issues)
        self.assertEqual(counts["А"], 2)
        self.assertEqual(counts["Б"], 1)

    def test_top_sorted_desc_and_limited(self):
        issues = [make_issue("C-3", assignee="А")] * 5 + [make_issue("C-4", assignee="Б")] * 3
        top = top_users(issues, size=1)
        self.assertEqual(top, [("А", 5)])


class TestLoggedTime(unittest.TestCase):
    """Проверка бинов залогированного времени."""

    def test_bins(self):
        self.assertEqual(logged_time_bins(0.5), "0")
        self.assertEqual(logged_time_bins(5), "3–8")
        self.assertEqual(logged_time_bins(100), "40+")

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            logged_time_bins(-1)

    def test_only_closed_with_timespent(self):
        issues = [make_issue("C-5", time_spent=2 * HOUR),
                  make_issue("C-6", time_spent=0),
                  make_issue("C-7", time_spent=5 * HOUR)]
        issues[2].resolved = None  # открытая задача не учитывается
        histogram = logged_time_histogram(issues)
        self.assertEqual(histogram["1–2"], 1)
        self.assertEqual(sum(histogram.values()), 1)


class TestSeverity(unittest.TestCase):
    """Проверка распределения по степени серьёзности."""

    def test_counts_all_priorities(self):
        issues = [make_issue("C-8", priority="Blocker"),
                  make_issue("C-9", priority="Major"),
                  make_issue("C-10", priority="Major")]
        counts = severity_counts(issues)
        self.assertEqual(counts["Blocker"], 1)
        self.assertEqual(counts["Major"], 2)
        self.assertEqual(counts["Trivial"], 0)


if __name__ == "__main__":
    unittest.main()
