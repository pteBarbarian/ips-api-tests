import allure
import pytest

from api_tests.checks import check_http, read_status
from api_tests.models import BolusStatus, ResetResult, ResetStatus

pytestmark = [
    pytest.mark.integration, pytest.mark.destructive,
    allure.feature("Pumps"), allure.story("Ручной сброс блокировки"),
]


@allure.title("POST /block/reset — пока причина сохраняется, сброс запрещён")
def test_reset_rejected_when_blocked(api_client, blocked_pump):
    response = api_client.reset_block(blocked_pump)
    check_http(response, 403)
    result = ResetResult.model_validate_json(response.content)
    assert result.status == ResetStatus.FAILED, f"{blocked_pump}: ожидался FAILED, получен {result}"
    assert result.message.strip(), f"{blocked_pump}: отказ без объяснения"

    state = read_status(api_client.get_status(blocked_pump))
    assert state.bolus_status == BolusStatus.BLOCKED and state.manual_action_required is True, (
        f"{blocked_pump}: после отказа должна сохраниться ручная блокировка, получено {state}"
    )


@allure.title("POST /block/reset — после нормализации помпа больше не требует ручного действия")
def test_reset_block_returns_valid_model(api_client, recovered_pump):
    response = api_client.reset_block(recovered_pump)
    check_http(response, 200)
    result = ResetResult.model_validate_json(response.content)
    assert result.status == ResetStatus.OK, f"{recovered_pump}: ожидался OK, получен {result}"
    assert result.message.strip(), f"{recovered_pump}: нет сообщения о сбросе"

    state = read_status(api_client.get_status(recovered_pump))
    assert state.manual_action_required is False, (
        f"{recovered_pump}: после успешного сброса ожидался manual_action_required=false, есть {state}"
    )
