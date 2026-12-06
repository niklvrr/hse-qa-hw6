# HW6. Статический анализ и CI

Для локального запуска нужны Python 3.12 и JDK 21. Из корня проекта выполните:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-analysis.txt
bash scripts/static-analysis.sh
```

Скрипт создаёт `static-analysis-report.md`. В GitHub Actions тот же скрипт запускает Black, Flake8, проверку когнитивной сложности, Pyrefly, Vulture, Bandit и pytest. Порядок виден в [workflow](.github/workflows/static-analysis.yml).

В [аналитическом отчёте](reports/analysis.md) описаны исправления и исключения. [Исходный вывод](reports/before.md) и [аудит тестов](reports/tests-audit.md) позволяют сверить замечания. Фактический отчёт доступен в артефакте `static-analysis-report` у [запуска GitHub Actions](https://github.com/niklvrr/hse-qa-hw6/actions).

Системные тесты сами запускают сервер из `server/`. Для запуска только набора тестов используйте `python -m pytest -q`.
