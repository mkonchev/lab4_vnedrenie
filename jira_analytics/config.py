# -*- coding: utf-8 -*-
"""Загрузка конфигурации из файла config.json."""
import json
import os


DEFAULTS = {
    "jira_base_url": "https://issues.apache.org/jira",
    "project": "KAFKA",
    "max_issues": 1500,
    "cache_path": "data/issues_cache.json",
    "output_dir": "output",
    "timeout_sec": 60,
    "verify_ssl": True,
}


class ConfigError(Exception):
    """Ошибка конфигурации: неверный или неполный файл config.json."""


def load_config(path):
    """Прочитать config.json и дополнить значения по умолчанию.

    :param path: путь к файлу конфигурации
    :return: словарь с настройками
    :raises ConfigError: если файл не найден или содержит некорректный JSON
    """
    cfg = dict(DEFAULTS)
    if not os.path.exists(path):
        raise ConfigError("Конфигурационный файл не найден: %s" % path)
    try:
        with open(path, encoding="utf-8") as fh:
            user_cfg = json.load(fh)
    except json.JSONDecodeError as exc:
        raise ConfigError("Некорректный JSON в %s: %s" % (path, exc)) from exc
    if not isinstance(user_cfg, dict):
        raise ConfigError("Конфигурация должна быть JSON-объектом")
    cfg.update(user_cfg)
    if not cfg["jira_base_url"].startswith(("http://", "https://")):
        raise ConfigError("jira_base_url должен начинаться с http:// или https://")
    return cfg
