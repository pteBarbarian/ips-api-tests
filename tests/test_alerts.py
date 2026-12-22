import allure
import pytest

from api_tests.checks import read_alerts
from api_tests.models import Alert, AlertLevel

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
