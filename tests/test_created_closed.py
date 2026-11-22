# -*- coding: utf-8 -*-
"""Юнит-тесты отчёта «заведённые и закрытые задачи по дням»."""
import unittest
from datetime import datetime, timedelta

from jira_analytics.analytics.created_closed import (created_closed_per_day,
                                                     cumulative_sums)
from jira_analytics.models import Issue


def make_issue(key, created, resolved):
    """Собрать тестовую задачу."""
    return Issue(key=key, created=created, resolved=resolved, priority="Minor",
                 assignee=None, reporter=None, time_spent=0, status_history=[])


class TestCreatedClosed(unittest.TestCase):
    """Проверка агрегации по дням и накопительных сумм."""

    def test_counts_per_day(self):
        base = datetime(2024, 5, 1)
        issues = [make_issue("B-1", base, base + timedelta(days=1)),
                  make_issue("B-2", base, base + timedelta(days=2)),
                  make_issue("B-3", base + timedelta(days=2), None)]
        days, created, closed = created_closed_per_day(issues)
        self.assertEqual(days[0], base.date())
        self.assertEqual(created[base.date()], 2)
        self.assertEqual(closed[(base + timedelta(days=1)).date()], 1)

    def test_cumulative_sums(self):
        self.assertEqual(cumulative_sums([1, 2, 3]), [1, 3, 6])
        self.assertEqual(cumulative_sums([]), [])

    def test_open_issue_not_in_closed(self):
        base = datetime(2024, 5, 1)
        days, created, closed = created_closed_per_day([make_issue("B-4", base, None)])
        self.assertEqual(sum(closed.values()), 0)
        self.assertEqual(sum(created.values()), 1)


if __name__ == "__main__":
    unittest.main()
