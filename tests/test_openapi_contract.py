"""Локальные проверки по сохранённой схеме учебного IPS."""

import json
from pathlib import Path

import allure

from api_tests.models import Alert, AlertLevel, PumpStatus

SPEC_PATH = Path(__file__).resolve().parents[1] / "openapi.json"
SPEC = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
BASE = "/api/v1/pumps/{pump_id}"
SCHEMAS = SPEC["components"]["schemas"]


@allure.title("OpenAPI — операции Pumps и подготовка через телеметрию")
def test_pumps_status_and_alert_operations_match_expected_contract():
    paths = SPEC["paths"]
    assert "get" in paths[BASE + "/status"]
    assert {"get", "delete"} <= paths[BASE + "/alerts"].keys()
    assert paths[BASE + "/alerts"]["delete"]["requestBody"]["required"] is True
    assert "delete" in paths[BASE + "/alerts/all"]
    assert "post" in paths[BASE + "/block/reset"]
    assert "post" in paths[BASE + "/telemetry"]


@allure.title("OpenAPI — в сохранённой схеме отсутствует POST /alerts/all")
def test_assignment_post_alerts_all_is_missing_from_supplied_openapi():
    path_item = SPEC["paths"][BASE + "/alerts/all"]
    assert "post" not in path_item, "POST появился в схеме. Обновите ожидания по его контракту."


@allure.title("OpenAPI — значения AlertLevel совпадают с моделью")
def test_alert_level_enum_matches_openapi():
    assert {item.value for item in AlertLevel} == set(SCHEMAS["AlertLevel"]["enum"])


@allure.title("Модель статуса различает пропущенное поле и явный null")
def test_pump_state_model_accepts_schema_optional_fields():
    model = PumpStatus.model_validate({"alerts_count": 0})
    assert model.alerts_count == 0
    assert model.is_on is None and "is_on" not in model.model_fields_set
    assert "is_on" in PumpStatus(is_on=None).model_fields_set


@allure.title("OpenAPI — запрос и ответ оповещения имеют общие поля и значения по умолчанию")
def test_alert_models_use_schema_defaults():
    fields = SCHEMAS["AlertRequest"]["properties"]
    assert fields == SCHEMAS["AlertResponse"]["properties"]
    assert set(Alert.model_fields) == set(fields)
    assert fields["timestamp"]["format"] == "date-time"
    assert Alert().model_dump() == {k: v["default"] for k, v in fields.items() if "default" in v}


@allure.title("Модель оповещения принимает крайние уровни off и critical")
def test_alert_enum_boundary_values_are_accepted_by_request_model():
    assert Alert.model_validate_json('{"level":"off"}').level == AlertLevel.OFF
    assert Alert.model_validate_json('{"level":"critical"}').level == AlertLevel.CRITICAL
