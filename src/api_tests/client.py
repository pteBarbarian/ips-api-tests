from http import HTTPMethod
from urllib.parse import quote

import allure
from requests import Response, Session

from api_tests.models import Alert, Telemetry


class PumpsClient:
    def __init__(self, base_url="https://ips.alexgallax-edu.ru", timeout=20, session=None):
        self.base_url = base_url.rstrip("/") + "/api/v1/pumps"
        self.timeout = timeout
        self.session = session if session is not None else Session()
        self.session.headers.update({"Accept": "application/json"})

    def close(self):
        self.session.close()

    def _request(self, method: HTTPMethod, pump_id: str, path: str, payload=None) -> Response:
        if not isinstance(pump_id, str) or not pump_id.strip() or pump_id in (".", ".."):
            raise ValueError("pump_id must be a non-empty string and a valid path segment")
        url = f"{self.base_url}/{quote(pump_id, safe='')}/{path}"
        return self.session.request(
            method=method, url=url, json=payload, timeout=self.timeout, allow_redirects=False
        )

    @allure.step("GET /status — помпа {pump_id}")
    def get_status(self, pump_id: str) -> Response:
        return self._request(HTTPMethod.GET, pump_id, "status")

    @allure.step("POST /telemetry — помпа {pump_id}, данные {data}")
    def send_telemetry(self, pump_id: str, data: Telemetry) -> Response:
        return self._request(HTTPMethod.POST, pump_id, "telemetry", data.model_dump(mode="json"))

    @allure.step("GET /alerts — помпа {pump_id}")
    def get_alerts(self, pump_id: str) -> Response:
        return self._request(HTTPMethod.GET, pump_id, "alerts")

    @allure.step("DELETE /alerts — помпа {pump_id}, оповещение {alert}")
    def delete_alert(self, pump_id: str, alert: Alert | dict | None) -> Response:
        payload = alert.model_dump(mode="json", exclude_unset=True) if isinstance(alert, Alert) else alert
        return self._request(HTTPMethod.DELETE, pump_id, "alerts", payload)

    @allure.step("DELETE /alerts/all — помпа {pump_id}")
    def delete_all_alerts(self, pump_id: str) -> Response:
        return self._request(HTTPMethod.DELETE, pump_id, "alerts/all")

    @allure.step("POST /alerts/all без тела — помпа {pump_id}")
    def post_all_alerts(self, pump_id: str) -> Response:
        return self._request(HTTPMethod.POST, pump_id, "alerts/all")

    @allure.step("POST /block/reset — помпа {pump_id}")
    def reset_block(self, pump_id: str) -> Response:
        return self._request(HTTPMethod.POST, pump_id, "block/reset")
