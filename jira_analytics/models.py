# -*- coding: utf-8 -*-
"""Модель задачи JIRA и преобразование сырого JSON в модель."""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Issue:
    """Задача JIRA в нормализованном виде.

    Attributes:
        key: ключ задачи (например, KAFKA-100).
        created: время создания (datetime, UTC).
        resolved: время закрытия (datetime или None для открытых задач).
        priority: степень серьёзности (имя приоритета).
        assignee: исполнитель или None.
        reporter: автор задачи или None.
        time_spent: залогированное время в секундах (0, если не логировалось).
        status_history: список (datetime, статус) — история смен статусов.
    """

    key: str
    created: datetime
    resolved: datetime | None
    priority: str
    assignee: str | None
    reporter: str | None
    time_spent: int
    status_history: list = field(default_factory=list)


def parse_iso(value):
    """Разобрать дату JIRA ('2024-01-02T03:04:05.000+0000') в datetime.

    :param value: строка даты JIRA или None
    :return: datetime или None
    """
    if not value:
        return None
    try:
        return datetime.strptime(value[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None


def issue_from_json(raw):
    """Построить Issue из JSON-объекта JIRA REST API.

    :param raw: словарь задачи в формате /rest/api/2/search
    :return: Issue
    """
    fields = raw.get("fields", {}) or {}
    history = []
    for item in (raw.get("changelog", {}) or {}).get("histories", []):
        for change in item.get("items", []):
            if change.get("field") == "status":
                state = change.get("toString") or change.get("to")
                dt = parse_iso(item.get("created"))
                if dt and state:
                    history.append((dt, state))
    history.sort(key=lambda pair: pair[0])
    return Issue(
        key=raw.get("key", ""),
        created=parse_iso(fields.get("created")) or datetime(1970, 1, 1),
        resolved=parse_iso(fields.get("resolutiondate")),
        priority=(fields.get("priority") or {}).get("name", "Undefined"),
        assignee=(fields.get("assignee") or {}).get("displayName"),
        reporter=(fields.get("reporter") or {}).get("displayName"),
        time_spent=int((fields.get("timespent") or 0)),
        status_history=history,
    )
