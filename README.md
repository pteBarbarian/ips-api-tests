# ips-api-tests

Задание № 2 по дисциплине «Автоматизация и тестирование ПО». Тесты раздела Pumps учебного симулятора IPS.

**Результат 22.12.2026** — 25 из 27 тестов прошли. Два теста воспроизводят расхождения с контрактом IPS. Пропусков и ожидаемых падений нет. [Отчёт Allure](docs/allure.html) открывается локально после распаковки архива. В GitHub скачайте HTML перед открытием.

- [Создание тестовых оповещений и пример POST /alerts/all](docs/alerts.md)
- [Воспроизведение двух ошибок](docs/findings.md)
- [Swagger стенда](https://ips.alexgallax-edu.ru/docs) и [снимок OpenAPI](openapi.json) от 22.12.2026

## Быстрый запуск

Нужны Python 3.11+ и доступ к учебному IPS. Проверено на Python 3.12.16. Выполняйте команды в папке с `pytest.ini`. Отдельный аккаунт, заранее созданные оповещения и переменные окружения не требуются. Фикстура выдаёт каждой проверке новый ID с UUID. Тесты изменяют состояние только у этих помп.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v --alluredir=allure-results --clean-alluredir
```

**Linux и macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v --alluredir=allure-results --clean-alluredir
```

Для отдельных команд ниже в PowerShell используйте `.\.venv\Scripts\python.exe` вместо `python`.

| Команда | Что запускает |
|---|---|
| `python src/create_alerts.py` | Демонстрацию двух оповещений и ответа POST |
| `python -m pytest -m integration -v` | 17 сценариев на стенде |
| `python -m pytest -m "not integration" -q` | 10 проверок клиента, моделей и локального снимка схемы |
| `python -m pytest --collect-only -q` | Список тестов без обращений к IPS |

## Покрытие

Все пути начинаются с `/api/v1/pumps/{pump_id}`.

| Операция | Сценариев | Проверяемый результат |
|---|---:|---|
| GET /status | 4 | Начальный объект и полный статус при 2.7, 2.8 и 2.9 ммоль/л |
| GET /alerts | 3 | Пустой список, состав пары и сообщения, отдельно время |
| DELETE /alerts | 5 | Удаление одного объекта, отсутствие тела, неизвестный уровень, неверное время с уровнем и без него |
| DELETE /alerts/all | 2 | Очистка полного и пустого списка |
| POST /alerts/all | 1 | Код 405, Allow, описание ошибки и неизменность обеих записей |
| POST /block/reset | 2 | Отказ 403 до нормализации, успех 200 после неё и повторный GET статуса |

Клиент и модели находятся в `src/api_tests/`, фикстуры в `tests/conftest.py`. Для подготовки используется POST /telemetry. В настройках новой помпы GET /settings показал low_critical_level = 2.8 и low_warning_level = 3.9. Значения для тестов находятся в `constants.py`. При изменении настроек нужно сверить ожидания со стендом.

## Как обновить отчёт

Для просмотра готового HTML достаточно браузера. Для сборки нового отчёта после запуска Pytest установите Java и Allure CLI. Здесь использованы Java 21 и Allure 2.34.1. При наличии Node.js и npm выполните следующие команды даже при коде возврата Pytest 1.

```bash
npm install --global allure-commandline@2.34.1
allure generate allure-results --clean --single-file -o allure-report
```

Откройте `allure-report/index.html`. Включённый в проект файл `docs/allure.html` сохраняет результат исходного прогона. Для обновления снимка скопируйте новый HTML поверх него.

GitHub Actions запускает тесты при push в `feature/api-tests`. Ручной запуск доступен после появления workflow в основной ветке. Если Pytest создал результаты, workflow собирает и сохраняет их вместе с отчётом в **Artifacts → pumps-allure** даже при падении теста. Статус неуспешного запуска сохраняется.
