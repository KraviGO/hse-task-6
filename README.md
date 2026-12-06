# Домашнее задание 6. Статический анализ и CI

Для локального запуска нужны Python 3.12 и JDK 17. Команды выполняются из папки с `requirements.txt`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-analysis.txt
java -version
bash scripts/check.sh
```

`scripts/check.sh` выполняет Black, Flake8, проверку когнитивной сложности, Pyrefly, Vulture, Bandit и pytest по порядку. Вывод и коды возврата записываются в `static-analysis-report.md`. Системные тесты автоматически запускают сервер из `server/` на свободном порту. Для проверки с отдельным сервером можно задать его URL в переменной `SERVER_URL`.

GitHub Actions запускает те же команды на `push` и `pull_request`. Фактический отчёт появляется на странице успешного прогона и в артефакте `static-analysis-report`.

- [Аналитический отчёт](reports/analysis.md)
- [Фактический отчёт локального прогона](reports/after/local-static-analysis-report.md)
- [Вывод анализаторов до исправлений](reports/before)
