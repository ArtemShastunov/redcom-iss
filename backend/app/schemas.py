from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from .models import UserRole
from .sanitize import sanitize_rich_text


Score = Literal[-1, 0, 1]

_RICH_TEXT_FIELDS = ("question", "what_was", "how_should_be", "impact", "comment")


# ---------- operators ----------


class OperatorIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    premium_name: str | None = Field(default=None, max_length=200)
    is_active: bool = True


class OperatorPatch(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    premium_name: str | None = Field(default=None, max_length=200)
    is_active: bool | None = None


class OperatorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    premium_name: str | None
    is_active: bool
    account_id: int | None = None
    account_login: str | None = None
    account_active: bool | None = None


class OperatorAccountIn(BaseModel):
    login: str | None = Field(default=None, max_length=64)
    password: str = Field(min_length=1, max_length=200)


class OperatorAccountOut(BaseModel):
    user_id: int
    login: str
    is_active: bool
    operator_id: int


# ---------- periods ----------


class PeriodIn(BaseModel):
    year: int = Field(ge=2024, le=2100)
    month: int = Field(ge=1, le=12)


class PeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    year: int
    month: int
    status: str
    closed_at: datetime | None


# ---------- users ----------


class UserShort(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    role: UserRole


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    login: str
    full_name: str
    role: UserRole
    is_active: bool
    operator_id: int | None
    created_at: datetime


class UserIn(BaseModel):
    login: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=200)
    full_name: str = Field(min_length=1, max_length=200)
    role: UserRole
    operator_id: int | None = None


class UserPatch(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    role: UserRole | None = None
    is_active: bool | None = None


class PasswordChangeIn(BaseModel):
    new_password: str = Field(min_length=1, max_length=200)


class ChangeCredentialsIn(BaseModel):
    current_password: str = Field(min_length=1, max_length=200)
    new_login: str | None = Field(default=None, min_length=1, max_length=64)
    new_password: str | None = Field(default=None, min_length=1, max_length=200)
    new_password_confirm: str | None = Field(default=None, min_length=1, max_length=200)


# ---------- evaluations ----------


class EvaluationIn(BaseModel):
    period_id: int
    operator_id: int
    supervisor_id: int | None = None
    call_date: datetime
    phone: str = Field(min_length=1, max_length=32)
    contract_number: str | None = None
    tone: Score
    completeness: Score
    dialog_1c: Score
    question: str | None = None
    what_was: str | None = None
    how_should_be: str | None = None
    impact: str | None = None
    comment: str | None = None

    @field_validator(*_RICH_TEXT_FIELDS)
    @classmethod
    def _sanitize(cls, v: str | None) -> str | None:
        return sanitize_rich_text(v)


class EvaluationPatch(BaseModel):
    call_date: datetime | None = None
    phone: str | None = Field(default=None, min_length=1, max_length=32)
    contract_number: str | None = None
    tone: Score | None = None
    completeness: Score | None = None
    dialog_1c: Score | None = None
    question: str | None = None
    what_was: str | None = None
    how_should_be: str | None = None
    impact: str | None = None
    comment: str | None = None
    supervisor_id: int | None = None

    @field_validator(*_RICH_TEXT_FIELDS)
    @classmethod
    def _sanitize(cls, v: str | None) -> str | None:
        return sanitize_rich_text(v)


class EvaluationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    period_id: int
    call_date: datetime
    phone: str
    contract_number: str | None
    tone: int
    completeness: int
    dialog_1c: int
    question: str | None
    what_was: str | None
    how_should_be: str | None
    impact: str | None
    comment: str | None
    created_at: datetime
    updated_at: datetime
    operator: OperatorOut
    supervisor: UserShort


# ---------- operator_periods ----------


class OperatorPeriodIn(BaseModel):
    calls_incoming: int = Field(default=0, ge=0)
    calls_outgoing: int = Field(default=0, ge=0)
    chats_bitrix: int = Field(default=0, ge=0)
    chats_mobile: int = Field(default=0, ge=0)
    callback_calls: int = Field(default=0, ge=0)
    has_critical_errors: bool = False
    critical_errors_reason: str | None = None
    override_tone: Score | None = None
    override_completeness: Score | None = None
    override_dialog: Score | None = None
    override_reason: str | None = None


class OperatorPeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    period_id: int
    calls_incoming: int
    calls_outgoing: int
    chats_bitrix: int
    chats_mobile: int
    callback_calls: int
    has_critical_errors: bool
    critical_errors_reason: str | None
    override_tone: int | None
    override_completeness: int | None
    override_dialog: int | None
    override_reason: str | None
    operator: OperatorOut

    @computed_field
    @property
    def calls_handled(self) -> int:
        return (
            (self.calls_incoming or 0)
            + (self.calls_outgoing or 0)
            + (self.chats_bitrix or 0)
            + (self.chats_mobile or 0)
        )


# ---------- supervisor_periods ----------


class SupervisorPeriodIn(BaseModel):
    norm_score: Score | None = None


class SupervisorPeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    period_id: int
    norm_score: int | None
    supervisor: UserShort


# ---------- debtor ----------


class DebtorPeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    year: int
    month: int
    created_at: datetime


class DebtorRowOut(BaseModel):
    name: str
    operator_id: int | None
    operator_name: str | None
    is_operator: bool
    previous_amount: float
    current_amount: float
    total: float
    percent_5: float
    net_amount: float


class DebtorReportOut(BaseModel):
    period_id: int
    year: int
    month: int
    rows: list[DebtorRowOut]
    total_previous: float
    total_current: float
    total_total: float
    total_percent_5: float
    total_net: float


class DebtorImportResult(BaseModel):
    period_id: int
    year: int
    month: int
    matched: int
    unmatched: list[str]
    previous_only: list[str] = []
    current_only: list[str] = []
