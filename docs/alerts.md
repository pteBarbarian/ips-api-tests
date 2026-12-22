# Как создать оповещения в IPS

Все шаги выполняются только на [учебном стенде](https://ips.alexgallax-edu.ru/docs). Пороговые значения относятся к настройкам симулятора. Для каждого опыта используйте новый ID. Повторный запуск на той же помпе может изменить число событий.

## Вариант 1. Готовый сценарий

После установки зависимостей выполните из корня проекта одну команду.

```bash
python src/create_alerts.py
```

Скрипт печатает новый ID, тела обоих запросов, полученный список и фактический ответ POST. После проверки оповещения остаются на этой тестовой помпе. Скопируйте напечатанный ID, чтобы посмотреть их в Swagger.

## Вариант 2. Вручную через Swagger

1. Получите уникальный ID командой `python -c "import uuid; print('ips-demo-' + uuid.uuid4().hex)"`. Используйте его во всех шагах этого опыта.
2. Откройте раздел Pumps. В `GET /api/v1/pumps/{pump_id}/alerts` нажмите **Try it out**, вставьте ID в поле `pump_id` и нажмите **Execute**. Ожидается HTTP 200 и `[]`.
3. Откройте `POST /api/v1/pumps/{pump_id}/telemetry`. Включите **Try it out**, укажите тот же ID и вставьте первое тело ниже. Перед отправкой замените пример времени текущим UTC. Его можно получить командой `python -c "from datetime import datetime, UTC; print(datetime.now(UTC).isoformat())"`.
4. Нажмите **Execute**. На стенде в ответ пришли HTTP 200 и `null`. Повторный GET оповещений покажет одно событие с `level = warning`.
5. Для того же ID отправьте второе тело с новым временем. Проверьте через GET, что теперь есть и `warning`, и `critical`. Не запускайте фоновый сценарий симуляции для этого ID.

Первое измерение создаёт предупреждение.

```json
{"glucose_value":3.0,"glucose_unit":"mmol/L","timestamp":"2026-12-22T18:05:37.948607Z"}
```

Второе измерение создаёт критическое оповещение.

```json
{"glucose_value":2.0,"glucose_unit":"mmol/L","timestamp":"2026-12-22T18:05:42.783866Z"}
```

## Что происходит с POST /alerts/all

В задании преподавателя этот метод указан. В [OpenAPI](https://ips.alexgallax-edu.ru/openapi.json) от 22.12.2026 для данного пути описан только DELETE, поэтому кнопки POST в Swagger нет. Воспроизвести запрос можно скриптом выше или командой ниже. Подставьте собственный ID вместо PUMP_ID. Для Windows используйте `curl.exe`.

```bash
curl -i -X POST "https://ips.alexgallax-edu.ru/api/v1/pumps/PUMP_ID/alerts/all"
```

Пример запроса без тела. ID заменён на условный.

```http
POST /api/v1/pumps/PUMP_ID/alerts/all HTTP/1.1
Host: ips.alexgallax-edu.ru
Accept: application/json
Content-Length: 0

```

Ответ учебного сервиса 22.12.2026 с существенными заголовками.

```http
HTTP/1.1 405 Method Not Allowed
Allow: DELETE
Content-Type: application/json

{"detail":"Method Not Allowed"}
```

Повторный `GET /alerts` вернул оба исходных объекта. Это отдельный отрицательный тест. Для очистки своего списка в Swagger выберите **DELETE** по тому же пути. После очистки ожидаются HTTP 200 и `[]`. Удаление оповещений и ручной сброс блокировки проверяются отдельно.
