from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Generic, Literal, TypeAlias, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class NotReported:
    """The source did not supply the field."""


@dataclass(frozen=True)
class ReportedWithoutValue:
    """The source explicitly supplied a null value."""


@dataclass(frozen=True)
class Reported(Generic[T]):
    """A parsed value and its source text, when supplied as text."""

    value: T
    source_text: str | None = None


Observation: TypeAlias = NotReported | ReportedWithoutValue | Reported[T]


@dataclass(frozen=True)
class SourceProvenance:
    source_name: str
    retrieved_at: datetime


@dataclass(frozen=True)
class CallerRequestScope:
    """Request details asserted by the caller, not proof of an upstream fetch."""

    source_name: str
    path: str
    query: str
    season: int
    round: int
    requested_limit: int | None
    requested_offset: int | None


@dataclass(frozen=True)
class Season:
    year: int
    source_year_text: str


@dataclass(frozen=True)
class Circuit:
    source_id: Observation[str]
    name: Observation[str]


@dataclass(frozen=True)
class Constructor:
    source_id: Observation[str]
    name: Observation[str]


@dataclass(frozen=True)
class RaceResult:
    driver_source_id: str
    driver_given_name: Observation[str]
    driver_family_name: Observation[str]
    constructor: Observation[Constructor]
    position: Observation[int]
    position_text: Observation[str]
    points: Observation[Decimal]
    status: Observation[str]
    classification: Literal["unknown"] = "unknown"


@dataclass(frozen=True)
class RaceEvent:
    season: Season
    round: int
    source_round_text: str
    name: Observation[str]
    date: Observation[date]
    circuit: Observation[Circuit]
    results: tuple[RaceResult, ...]
    provenance: SourceProvenance
    coverage: Literal["unverified"] = "unverified"
    caller_request_scope: CallerRequestScope | None = None
