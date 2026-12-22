from datetime import UTC, datetime

from api_tests.constants import GLUCOSE_UNIT
from api_tests.models import Telemetry


def make_telemetry(glucose: float) -> Telemetry:
    return Telemetry(
        glucose_value=glucose,
        glucose_unit=GLUCOSE_UNIT,
        timestamp=datetime.now(UTC),
    )
