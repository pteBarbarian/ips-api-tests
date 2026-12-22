from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict
from pydantic.experimental.missing_sentinel import MISSING


class AlertLevel(StrEnum):
    OFF = "off"
    NOTIFICATION = "notification"
    WARNING = "warning"
    CRITICAL = "critical"


class GlucoseLevel(StrEnum):
    NORMAL = "normal"
    LOW = "low"
    HIGH = "high"


class BolusStatus(StrEnum):
    PUMP_OFF = "pump_off"
    LIMIT_CHECK = "limit_check"
    ALLOWED = "allowed"
    WITH_WARNING = "with_warning"
    SUSPENDED = "suspended"
    BLOCKED = "blocked"


class PumpStatus(BaseModel):
    model_config = ConfigDict(strict=True)

    is_on: bool | None = None
    current_glucose_value: float | None = None
    glucose_level: GlucoseLevel | None = None
    alert_level: AlertLevel | None = None
    bolus_status: BolusStatus | None = None
    basal_speed_pc: int | None = None
    manual_action_required: bool | None = None
    message: str | None = None
    action_message: str | None = None
    alerts_count: int = 0


class Telemetry(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: datetime


class Alert(BaseModel):
    # У AlertRequest и AlertResponse совпадают поля. Пропущенный ключ допустим,
    # а явный null для level и timestamp в схеме не предусмотрен.
    model_config = ConfigDict(strict=True)

    level: AlertLevel | MISSING = MISSING
    level_str: str = ""
    message: str = ""
    action_message: str = ""
    timestamp: datetime | MISSING = MISSING


class ValidationIssue(BaseModel):
    loc: list[str | int]
    msg: str
    type: str


class HTTPValidationError(BaseModel):
    detail: list[ValidationIssue] | MISSING = MISSING


class ResetStatus(StrEnum):
    FAILED = "FAILED"
    OK = "OK"


class ResetResult(BaseModel):
    # В OpenAPI status — строка. Конкретное значение проверяет сценарий.
    status: str
    message: str
