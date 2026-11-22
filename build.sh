#!/usr/bin/env bash
# Сборка дистрибутива jira-analytics (Linux)
python3 build.py && python3 -m unittest discover -s tests -v
