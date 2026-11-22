# -*- coding: utf-8 -*-
"""REST-клиент JIRA: поиск задач с пагинацией, кэширование и обработка ошибок."""
import json
import logging
import os
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

from .models import issue_from_json

LOGGER = logging.getLogger(__name__)


class JiraApiError(Exception):
    """Ошибка взаимодействия с JIRA REST API (сеть, HTTP, лимиты)."""


class JiraClient:
    """Клиент JIRA REST API v2 (только чтение, публичные проекты).

    :param base_url: адрес JIRA (например, https://issues.apache.org/jira)
    :param timeout_sec: тайм-аут HTTP-запроса
    :param verify_ssl: проверять сертификат сервера
    """

    SEARCH_PATH = "/rest/api/2/search"

    def __init__(self, base_url, timeout_sec=60, verify_ssl=True):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_sec
        self._ctx = None if verify_ssl else ssl._create_unverified_context()

    def _get_json(self, path, params=None):
        """Выполнить GET-запрос и вернуть разобранный JSON.

        :raises JiraApiError: при сетевой ошибке или коде HTTP != 200
        """
        url = self._base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        LOGGER.debug("GET %s", url)
        request = urllib.request.Request(url, headers={"User-Agent": "jira-analytics/1.0"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=self._timeout,
                                            context=self._ctx) as response:
                    return json.loads(response.read().decode("utf-8"))
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
                LOGGER.warning("Попытка %d не удалась: %s", attempt + 1, exc)
                if attempt == 2:
                    raise JiraApiError("Не удалось выполнить запрос к %s: %s" % (url, exc)) from exc
                time.sleep(2 * (attempt + 1))

    def search(self, jql, fields, max_issues=0, expand=None):
        """Выполнить JQL-поиск с постраничной выборкой.

        :param jql: JQL-строка
        :param fields: список полей задачи
        :param max_issues: максимум задач (0 — без ограничения)
        :param expand: доп. разделы API (например, changelog)
        :return: список задач в сыром JSON-виде
        """
        issues, start, page_size = [], 0, 100
        while True:
            params = {
                "jql": jql,
                "fields": ",".join(fields),
                "maxResults": page_size,
                "startAt": start,
            }
            if expand:
                params["expand"] = expand
            data = self._get_json(self.SEARCH_PATH, params)
            batch = data.get("issues", [])
            issues.extend(batch)
            total = data.get("total", len(issues))
            LOGGER.info("Загружено %d из %d задач", len(issues), total)
            if not batch or len(issues) >= total:
                break
            if max_issues and len(issues) >= max_issues:
                issues = issues[:max_issues]
                break
            start += page_size
        return issues

    def fetch_closed_issues(self, project, max_issues=0):
        """Загрузить закрытые задачи проекта с историей статусов.

        :param project: ключ проекта (например, KAFKA)
        :param max_issues: максимум задач (0 — все закрытые)
        :return: список Issue
        """
        jql = "project = %s AND resolution IS NOT EMPTY ORDER BY resolutiondate DESC" % project
        raw = self.search(jql,
                          ["created", "resolutiondate", "priority", "assignee",
                           "reporter", "timespent", "status"],
                          max_issues=max_issues,
                          expand="changelog")
        return [issue_from_json(item) for item in raw]


def load_or_fetch_closed_issues(cfg):
    """Загрузить задачи из кэша либо из REST API с сохранением кэша.

    :param cfg: словарь конфигурации
    :return: список Issue
    """
    cache_path = cfg["cache_path"]
    if cache_path and os.path.exists(cache_path):
        LOGGER.info("Задачи загружены из кэша %s", cache_path)
        with open(cache_path, encoding="utf-8") as fh:
            return [issue_from_json(item) for item in json.load(fh)]
    client = JiraClient(cfg["jira_base_url"], cfg["timeout_sec"], cfg["verify_ssl"])
    issues = client.fetch_closed_issues(cfg["project"], cfg["max_issues"])
    if cache_path:
        os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as fh:
            json.dump([{ "key": i.key,
                         "fields": {
                             "created": i.created.isoformat(),
                             "resolutiondate": i.resolved.isoformat() if i.resolved else None,
                             "priority": {"name": i.priority},
                             "assignee": {"displayName": i.assignee} if i.assignee else None,
                             "reporter": {"displayName": i.reporter} if i.reporter else None,
                             "timespent": i.time_spent,
                         },
                         "changelog": {"histories": [
                             {"created": dt.isoformat(), "items": [{"field": "status", "to": st}]}
                             for dt, st in i.status_history]} } for i in issues], fh,
                      ensure_ascii=False)
        LOGGER.info("Кэш сохранён: %s", cache_path)
    return issues
