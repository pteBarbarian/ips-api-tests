import re
from http import HTTPMethod

import allure
import pytest

from api_tests.checks import check_http, read_alerts
from api_tests.models import Alert, AlertLevel, HTTPValidationError

pytestmark = [pytest.mark.integration, allure.feature("Pumps"), allure.story("Оповещения")]


@allure.title("GET /alerts — у новой помпы список пуст")
def test_new_pump_has_no_alerts(api_client, pump_id):
    alerts = read_alerts(api_client.get_alerts(pump_id))
    assert alerts == [], f"{pump_id}: ожидался пустой список, получено {alerts}"


@allure.title("GET /alerts — два измерения создают warning и critical с текстом")
@allure.severity(allure.severity_level.CRITICAL)
def test_get_pump_alerts_returns_valid_models(api_client, pump_id, two_alerts):
    alerts = read_alerts(api_client.get_alerts(pump_id))
    assert alerts, f"{pump_id}: после телеметрии ожидались оповещения"
    levels = [item.level for item in alerts]
    assert len(levels) == 2 and set(levels) == {AlertLevel.WARNING, AlertLevel.CRITICAL}, (
        f"{pump_id}: ожидались по одному warning и critical, получено {levels}"
    )
    incomplete = {
        index: sorted(set(Alert.model_fields) - item.model_fields_set)
        for index, item in enumerate(alerts) if item.model_fields_set != set(Alert.model_fields)
    }
    assert not incomplete, f"{pump_id}: отсутствуют поля по индексам {incomplete}"
    empty = [i for i, item in enumerate(alerts) if not item.message.strip()]
    assert not empty, f"{pump_id}: пустой текст оповещения по индексам {empty}"


@pytest.mark.destructive
@allure.title("DELETE /alerts — удаляется только warning, critical сохраняется")
def test_delete_existing_alert(api_client, pump_id, alerts_before_change):
    by_level = {item.level: item for item in alerts_before_change}
    target = by_level[AlertLevel.WARNING]
    expected = [by_level[AlertLevel.CRITICAL]]

    remaining = read_alerts(api_client.delete_alert(pump_id, target))
    after = read_alerts(api_client.get_alerts(pump_id))
    assert remaining == expected, f"{pump_id}: DELETE для {target} вернул {remaining}, ждали {expected}"
    assert after == expected, f"{pump_id}: после удаления warning ожидалось {expected}, есть {after}"


@pytest.mark.destructive
@allure.title("DELETE /alerts/all — оба оповещения исчезают и при повторном чтении")
def test_delete_all_alerts_clears_list(api_client, pump_id, alerts_before_change):
    result = read_alerts(api_client.delete_all_alerts(pump_id))
    after = read_alerts(api_client.get_alerts(pump_id))
    assert result == [], f"{pump_id}: после очистки {alerts_before_change} получено {result}"
    assert after == [], f"{pump_id}: при повторном GET остались {after}"


@pytest.mark.destructive
@allure.title("DELETE /alerts/all — очистка пустого списка возвращает пустой список")
def test_clear_empty_list(api_client, pump_id):
    before = read_alerts(api_client.get_alerts(pump_id))
    assert before == [], f"{pump_id}: новая помпа уже содержит {before}"
    result = read_alerts(api_client.delete_all_alerts(pump_id))
    after = read_alerts(api_client.get_alerts(pump_id))
    assert result == [], f"{pump_id}: при очистке пустого списка получено {result}"
    assert after == [], f"{pump_id}: после очистки появились {after}"


@allure.title("GET /alerts — время каждого оповещения содержит Z или смещение UTC")
def test_alert_timestamps_have_offset(api_client, pump_id, two_alerts):
    response = api_client.get_alerts(pump_id)
    alerts = read_alerts(response)
    assert alerts, f"{pump_id}: нет данных для проверки времени"
    raw = response.json()
    allure.attach(response.text, "Исходный ответ GET /alerts", allure.attachment_type.JSON)
    invalid = {
        index: row.get("timestamp") for index, row in enumerate(raw)
        if not re.search(r"(?:[Zz]|[+-]\d{2}:\d{2})$", row.get("timestamp", ""))
    }
    assert not invalid, (
        f"{pump_id}: в timestamp нет смещения UTC по RFC 3339. "
        f"Индекс и исходное значение: {invalid}"
    )


def ordered(alerts: list[Alert]) -> list[Alert]:
    # В подготовленной паре уровни различны, порядок выдачи API не определён.
    return sorted(alerts, key=lambda a: a.level)


@pytest.mark.parametrize(
    "payload, location",
    [
        pytest.param(None, ["body"], id="missing-body"),
        pytest.param({"level": "not-a-valid-alert-level"}, ["body", "level"], id="invalid-level"),
        pytest.param(
            {"level": AlertLevel.WARNING, "timestamp": "not-a-date-time"},
            ["body", "timestamp"], id="invalid-time-with-level",
        ),
        pytest.param(
            {"timestamp": "not-a-date-time"}, ["body", "timestamp"], id="invalid-time-without-level",
        ),
    ],
)
@allure.title("DELETE /alerts — ошибка 422 в {location}, тело {payload}")
def test_delete_alert_rejects_invalid_values(
    api_client, pump_id, alerts_before_change, payload, location
):
    response = api_client.delete_alert(pump_id, payload)
    allure.attach(
        f"DELETE {response.url}\nТело: {payload}\nHTTP {response.status_code}\n{response.text}",
        "Проверка входных данных", allure.attachment_type.TEXT,
    )
    after = read_alerts(api_client.get_alerts(pump_id))
    assert ordered(after) == ordered(alerts_before_change), (
        f"{pump_id}: DELETE {payload} изменил список {alerts_before_change} на {after}"
    )
    check_http(response, 422)
    error = HTTPValidationError.model_validate_json(response.content)
    assert "detail" in error.model_fields_set, f"{pump_id}: нет detail для {payload}: {response.text}"
    locations = [issue.loc for issue in error.detail]
    assert location in locations, f"{pump_id}: для {payload} ожидалось {location}, получено {locations}"


@allure.title("POST /alerts/all — 405, разрешён DELETE, оба оповещения сохранены")
def test_post_all_alerts_not_allowed(api_client, pump_id, alerts_before_change):
    response = api_client.post_all_alerts(pump_id)
    allow = response.headers.get("Allow", "")
    allure.attach(
        f"POST {response.url} (без тела)\nHTTP {response.status_code}\nAllow: {allow}\n{response.text}",
        "Запрос и ответ", allure.attachment_type.TEXT,
    )
    check_http(response, 405)
    assert {item.strip() for item in allow.split(",")} == {HTTPMethod.DELETE}, (
        f"{pump_id}: ожидался Allow: DELETE, получено {allow!r}"
    )
    assert response.json().get("detail") == "Method Not Allowed", (
        f"{pump_id}: неожиданное описание ошибки 405: {response.text}"
    )
    after = read_alerts(api_client.get_alerts(pump_id))
    assert ordered(after) == ordered(alerts_before_change), (
        f"{pump_id}: POST изменил список {alerts_before_change} на {after}"
    )
