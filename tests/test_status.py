import allure
import pytest

from api_tests.checks import check_http, read_status
from api_tests.constants import ABOVE_THRESHOLD, BELOW_THRESHOLD, BLOCK_THRESHOLD
from api_tests.models import AlertLevel, BolusStatus, GlucoseLevel, PumpStatus
from api_tests.telemetry import make_telemetry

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


def low_glucose_status(glucose: float, blocked: bool) -> PumpStatus:
    return PumpStatus(
        is_on=True,
        current_glucose_value=glucose,
        glucose_level=GlucoseLevel.LOW,
        alert_level=AlertLevel.CRITICAL if blocked else AlertLevel.WARNING,
        bolus_status=BolusStatus.BLOCKED if blocked else BolusStatus.SUSPENDED,
        basal_speed_pc=0 if blocked else 20,
        manual_action_required=blocked,
        message=("Критическое понижение уровня глюкозы!" if blocked
                 else "Существенное понижение уровня глюкозы"),
        action_message=("Подача инсулина заблокирована" if blocked
                        else "Минимальная подача инсулина"),
        alerts_count=1,
    )


@pytest.mark.parametrize(
    "glucose, blocked",
    [
        pytest.param(BELOW_THRESHOLD, True, id="below-blocked"),
        pytest.param(BLOCK_THRESHOLD, True, id="at-threshold-blocked"),
        pytest.param(ABOVE_THRESHOLD, False, id="above-suspended"),
    ],
)
@allure.title("GET /status — состояние на границе блокировки при {glucose} ммоль/л")
def test_threshold(api_client, pump_id, glucose, blocked):
    check_http(api_client.send_telemetry(pump_id, make_telemetry(glucose)), 200)
    expected = low_glucose_status(glucose, blocked)
    actual = read_status(api_client.get_status(pump_id))
    check_status(actual, expected, f"{pump_id}, глюкоза {glucose} ммоль/л")
