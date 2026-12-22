import allure
import pytest

from api_tests.checks import read_status
from api_tests.models import AlertLevel, BolusStatus, GlucoseLevel, PumpStatus

pytestmark = [pytest.mark.integration, allure.feature("Pumps"), allure.story("Статус")]


def check_status(actual: PumpStatus, expected: PumpStatus, context: str):
    missing = expected.model_fields_set - actual.model_fields_set
    assert not missing, f"{context}: в ответе нет полей {sorted(missing)}"
    assert actual == expected, f"{context}: получено {actual}, ожидалось {expected}"


@allure.title("GET /status — новая помпа включена и не требует ручного действия")
def test_new_pump_status(api_client, pump_id):
    expected = PumpStatus(
        is_on=True, current_glucose_value=None, glucose_level=GlucoseLevel.NORMAL,
        alert_level=AlertLevel.OFF, bolus_status=BolusStatus.ALLOWED, basal_speed_pc=100,
        manual_action_required=False, message="", action_message="", alerts_count=0,
    )
    check_status(read_status(api_client.get_status(pump_id)), expected, pump_id)
