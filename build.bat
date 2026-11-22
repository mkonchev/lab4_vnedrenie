@echo off
rem Сборка дистрибутива jira-analytics (Windows)
python build.py
python -m unittest discover -s tests -v
