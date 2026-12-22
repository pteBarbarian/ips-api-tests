"""Общие фикстуры. У каждого теста свой идентификатор на учебном стенде."""

from collections.abc import Iterator
from uuid import uuid4

import allure
import pytest

from api_tests.checks import read_alerts
from api_tests.client import PumpsClient
from api_tests.constants import BLOCKING_GLUCOSE, WARNING_GLUCOSE
from api_tests.models import AlertLevel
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
