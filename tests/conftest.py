"""Общие фикстуры. У каждого теста свой идентификатор на учебном стенде."""

from collections.abc import Iterator
from uuid import uuid4

import allure
import pytest

from api_tests.checks import read_alerts, read_status
from api_tests.client import PumpsClient
from api_tests.constants import BLOCKING_GLUCOSE, NORMAL_GLUCOSE, WARNING_GLUCOSE
from api_tests.models import AlertLevel, BolusStatus, GlucoseLevel
from api_tests.telemetry import make_telemetry


@pytest.fixture(scope="session")
def api_client() -> Iterator[PumpsClient]:
    client = PumpsClient()
    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def pump_id() -> str:
    return f"ips-test-{uuid4().hex}"


def measure(client: PumpsClient, pump_id: str, glucose: float) -> None:
    response = client.send_telemetry(pump_id, make_telemetry(glucose))
    if response.status_code != 200:
        pytest.fail(
            f"Помпа {pump_id}: не удалось передать {glucose} ммоль/л, "
            f"HTTP {response.status_code}, {response.text}"
        )


@pytest.fixture
def two_alerts(api_client, pump_id):
    with allure.step("Подготовить warning и critical на одной помпе"):
        measure(api_client, pump_id, WARNING_GLUCOSE)
        measure(api_client, pump_id, BLOCKING_GLUCOSE)


@pytest.fixture
def alerts_before_change(api_client, pump_id, two_alerts):
    before = read_alerts(api_client.get_alerts(pump_id))
    if len(before) != 2 or {a.level for a in before} != {AlertLevel.WARNING, AlertLevel.CRITICAL}:
        pytest.fail(f"{pump_id}: для изменения нужны warning и critical, получено {before}")
    return before


@pytest.fixture
def blocked_pump(api_client, pump_id):
    measure(api_client, pump_id, BLOCKING_GLUCOSE)
    state = read_status(api_client.get_status(pump_id))
    if state.bolus_status != BolusStatus.BLOCKED or state.manual_action_required is not True:
        pytest.fail(f"{pump_id}: не удалось подготовить ручную блокировку, получено {state}")
    return pump_id


@pytest.fixture
def recovered_pump(api_client, blocked_pump):
    measure(api_client, blocked_pump, NORMAL_GLUCOSE)
    state = read_status(api_client.get_status(blocked_pump))
    if state.glucose_level != GlucoseLevel.NORMAL or state.manual_action_required is not True:
        pytest.fail(f"{blocked_pump}: ожидалась нормальная глюкоза до ручного сброса, есть {state}")
    return blocked_pump
