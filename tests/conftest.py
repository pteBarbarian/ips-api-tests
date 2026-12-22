"""Общие фикстуры. У каждого теста свой идентификатор на учебном стенде."""

from collections.abc import Iterator
from uuid import uuid4

import pytest

from api_tests.client import PumpsClient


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
