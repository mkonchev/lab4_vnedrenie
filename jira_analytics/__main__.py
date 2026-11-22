# -*- coding: utf-8 -*-
"""Точка входа: загрузка данных, построение шести отчётов, сводка в консоль."""
import logging
import sys

from . import __version__
from .analytics import (plot_created_closed, plot_logged_time, plot_open_duration,
                        plot_severity, plot_state_durations, plot_top_users)
from .client import JiraApiError, load_or_fetch_closed_issues
from .config import ConfigError, load_config

DEFAULT_CONFIG = "config.json"

LOGGER = logging.getLogger(__name__)

def run(config_path=DEFAULT_CONFIG):
    """Выполнить полный цикл аналитики: данные → шесть PNG → сводка.

    :param config_path: путь к config.json
    :return: 0 при успехе, 2 при ошибке конфигурации, 1 при ошибке API
    """
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        cfg = load_config(config_path)
    except ConfigError as exc:
        LOGGER.error("Ошибка конфигурации: %s", exc)
        return 2
    try:
        issues = load_or_fetch_closed_issues(cfg)
    except JiraApiError as exc:
        LOGGER.error("Ошибка обращения к JIRA: %s", exc)
        return 1
    if not issues:
        LOGGER.error("Задачи не получены — проверьте проект и соединение")
        return 1

    LOGGER.info("Получено %d закрытых задач проекта %s", len(issues), cfg["project"])
    outputs = {
        "Гистограмма времени в открытом состоянии": plot_open_duration(issues, cfg["output_dir"]),
        "Диаграммы времени по состояниям": plot_state_durations(issues, cfg["output_dir"]),
        "Заведённые/закрытые в день + итог": plot_created_closed(issues, cfg["output_dir"]),
        "Топ-30 пользователей": plot_top_users(issues, cfg["output_dir"]),
        "Залогированное время": plot_logged_time(issues, cfg["output_dir"]),
        "Степень серьёзности": plot_severity(issues, cfg["output_dir"]),
    }
    for title, paths in outputs.items():
        paths = paths if isinstance(paths, list) else [paths]
        for path in paths:
            print("%-45s -> %s" % (title, path))
    LOGGER.info("Отчёты jira-analytics %s построены", __version__)
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CONFIG))
