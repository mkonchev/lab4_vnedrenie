# -*- coding: utf-8 -*-
"""Юнит-тесты моделей и клиента JIRA (на фальшивом HTTP-ответе)."""
import json
import unittest
from unittest.mock import patch

from jira_analytics.client import JiraClient
from jira_analytics.config import ConfigError, load_config
from jira_analytics.models import issue_from_json, parse_iso


class TestModels(unittest.TestCase):
    """Проверка разбора данных JIRA REST API."""

    SAMPLE = {
        "key": "KAFKA-1",
        "fields": {
            "created": "2024-01-02T10:00:00.000+0000",
            "resolutiondate": "2024-01-05T10:00:00.000+0000",
            "priority": {"name": "Critical"},
            "assignee": {"displayName": "Agent A"},
            "reporter": {"displayName": "User B"},
            "timespent": 7200,
        },
        "changelog": {"histories": [{
            "created": "2024-01-03T10:00:00.000+0000",
            "items": [{"field": "status", "to": "In Progress"}],
        }]},
    }

    def test_parse_iso(self):
        dt = parse_iso("2024-01-02T10:00:00.000+0000")
        self.assertEqual((dt.year, dt.month, dt.day, dt.hour), (2024, 1, 2, 10))
        self.assertIsNone(parse_iso(None))

    def test_issue_from_json(self):
        issue = issue_from_json(self.SAMPLE)
        self.assertEqual(issue.key, "KAFKA-1")
        self.assertEqual(issue.priority, "Critical")
        self.assertEqual(issue.time_spent, 7200)
        self.assertEqual(issue.status_history[0][1], "In Progress")


class FakeResponse:
    """Фальшивый HTTP-ответ с JSON-содержимым."""

    def __init__(self, payload):
        self._payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._payload


class TestJiraClient(unittest.TestCase):
    """Проверка пагинации поиска на моках."""

    def test_search_paginates(self):
        client = JiraClient("https://issues.example.com/jira")
        page_one = {"issues": [{"key": "X-1"}, {"key": "X-2"}], "total": 3}
        page_two = {"issues": [{"key": "X-3"}], "total": 3}
        with patch("urllib.request.urlopen",
                   side_effect=[FakeResponse(page_one), FakeResponse(page_two)]):
            issues = client.search("project = X", ["created"], max_issues=3)
        self.assertEqual([i["key"] for i in issues], ["X-1", "X-2", "X-3"])


class TestConfig(unittest.TestCase):
    """Проверка загрузки конфигурации."""

    def test_load_config_defaults(self):
        cfg = load_config("config.json")
        self.assertEqual(cfg["project"], "KAFKA")
        self.assertTrue(cfg["jira_base_url"].startswith("https://"))

    def test_missing_file_raises(self):
        with self.assertRaises(ConfigError):
            load_config("no_such_config.json")


if __name__ == "__main__":
    unittest.main()
