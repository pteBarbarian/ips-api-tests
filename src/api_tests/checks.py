from pydantic import TypeAdapter
from requests import Response

from api_tests.models import Alert, PumpStatus


def check_http(response: Response, expected: int) -> None:
    request = response.request
    assert response.status_code == expected, (
        f"{request.method} {request.url}, тело {request.body!r}: ожидался HTTP {expected}, "
        f"получен {response.status_code}. Ответ: {response.text[:800]}"
    )


def read_status(response: Response) -> PumpStatus:
    check_http(response, 200)
    return PumpStatus.model_validate_json(response.content)


alerts_adapter = TypeAdapter(list[Alert])


def read_alerts(response: Response) -> list[Alert]:
    check_http(response, 200)
    return alerts_adapter.validate_json(response.content)
