"""Демонстрация на новом ID. Запуск из корня: python src/create_alerts.py."""

from uuid import uuid4

from api_tests.checks import check_http, read_alerts
from api_tests.client import PumpsClient
from api_tests.constants import BLOCKING_GLUCOSE, WARNING_GLUCOSE
from api_tests.models import AlertLevel
from api_tests.telemetry import make_telemetry


def main():
    client = PumpsClient()
    pump_id = f"ips-demo-{uuid4().hex}"
    print(f"pump_id = {pump_id}")
    try:
        for glucose in (WARNING_GLUCOSE, BLOCKING_GLUCOSE):
            data = make_telemetry(glucose)
            response = client.send_telemetry(pump_id, data)
            print("POST /telemetry", data.model_dump_json(), "→", response.status_code)
            check_http(response, 200)

        before = read_alerts(client.get_alerts(pump_id))
        print("GET /alerts", [item.model_dump(mode="json") for item in before])
        if len(before) != 2 or {a.level for a in before} != {AlertLevel.WARNING, AlertLevel.CRITICAL}:
            raise RuntimeError("Не получена пара warning и critical")

        response = client.post_all_alerts(pump_id)
        print(f"POST {response.url} (без тела)")
        print(f"HTTP {response.status_code}, Allow: {response.headers.get('Allow')}")
        print(response.text)
        after = read_alerts(client.get_alerts(pump_id))
        if sorted(before, key=lambda a: a.level) != sorted(after, key=lambda a: a.level):
            raise RuntimeError(f"После POST список изменился: {after}")
        print("Повторный GET /alerts подтвердил сохранность обоих оповещений.")
        check_http(response, 405)
    finally:
        client.close()


if __name__ == "__main__":
    main()
