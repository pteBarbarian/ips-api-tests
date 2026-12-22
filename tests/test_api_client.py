import allure
import pytest

from api_tests.client import PumpsClient


class FakeResponse:
    status_code = 200


class FakeSession:
    def __init__(self):
        self.headers = {}
        self.calls = []
        self.closed = False

    def request(self, **kwargs):
        self.calls.append(kwargs)
        return FakeResponse()

    def close(self):
        self.closed = True


@allure.title("Клиент отправляет GET /status с заданными URL и таймаутом")
def test_api_client_uses_expected_status_url_and_timeout():
    session = FakeSession()
    client = PumpsClient("https://example.test/", timeout=3, session=session)

    response = client.get_status("pump-123")

    assert response.status_code == 200
    assert session.calls[0]["method"] == "GET"
    assert session.calls[0]["url"] == "https://example.test/api/v1/pumps/pump-123/status"
    assert session.calls[0]["timeout"] == 3
    assert session.headers["Accept"] == "application/json"


@pytest.mark.parametrize("pump_id", ["", "   "], ids=["empty", "spaces"])
@allure.title("Клиент отклоняет пустой ID помпы — {param_id}")
def test_api_client_rejects_blank_pump_id(pump_id):
    client = PumpsClient("https://example.test", session=FakeSession())

    with pytest.raises(ValueError, match="pump_id must be a non-empty string"):
        client.get_status(pump_id)


@allure.title("Клиент кодирует ID со слешем как один сегмент URL")
def test_api_client_url_encodes_pump_id_as_one_path_segment():
    session = FakeSession()
    client = PumpsClient("https://example.test", session=session)

    client.get_alerts("pump/one")

    assert session.calls[0]["url"].endswith("/api/v1/pumps/pump%2Fone/alerts")
