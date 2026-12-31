import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import TypeVar
from urllib.parse import urlsplit

from f1_platform.domain import (
    CallerRequestScope,
    Circuit,
    Constructor,
    NotReported,
    Observation,
    RaceEvent,
    RaceResult,
    Reported,
    ReportedWithoutValue,
    Season,
    SourceProvenance,
)

T = TypeVar("T")
_POINTS_PATTERN = re.compile(r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_SOURCE_NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_REQUEST_PATH_PATTERN = re.compile(
    r"/ergast/f1/(?P<season>[0-9]{4})/(?P<round>[0-9]{1,2})/results(?:/|\.json)"
)
_REQUEST_QUERY_PATTERN = re.compile(
    r"(?:limit|offset)=[0-9]+(?:&(?:limit|offset)=[0-9]+)?"
)


class RaceResultNormalizationError(ValueError):
    """A race-results response cannot be normalized without guessing."""


@dataclass(frozen=True)
class PreparedRequestContext:
    """Non-secret path/query details asserted to come from a prepared request."""

    source_name: str
    path: str
    query: str = ""

    def __post_init__(self) -> None:
        _scope_from_prepared(self)


def _object(value: object, path: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise RaceResultNormalizationError(f"{path}: expected an object")
    return value


def _array(value: object, path: str) -> list[object]:
    if not isinstance(value, list):
        raise RaceResultNormalizationError(f"{path}: expected an array")
    return value


def _required(data: dict[str, object], key: str, path: str) -> object:
    if key not in data:
        raise RaceResultNormalizationError(f"{path}.{key}: required field is missing")
    return data[key]


def _text(value: object, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RaceResultNormalizationError(f"{path}: expected a non-empty string")
    return value


def _observe(
    data: dict[str, object],
    key: str,
    path: str,
    parse: Callable[[object, str], T],
) -> Observation[T]:
    if key not in data:
        return NotReported()
    value = data[key]
    if value is None:
        return ReportedWithoutValue()
    return Reported(
        value=parse(value, f"{path}.{key}"),
        source_text=value if isinstance(value, str) else None,
    )


def _integer(value: object, path: str, minimum: int) -> int:
    text = _text(value, path)
    if not text.isascii() or not text.isdecimal():
        raise RaceResultNormalizationError(f"{path}: expected an integer string")
    try:
        number = int(text)
    except ValueError as exc:
        raise RaceResultNormalizationError(f"{path}: invalid integer string") from exc
    if number < minimum:
        raise RaceResultNormalizationError(f"{path}: must be at least {minimum}")
    return number


def _request_query(query: object, path: str) -> dict[str, int]:
    if not isinstance(query, str):
        raise RaceResultNormalizationError(f"{path}: expected a query string")
    if not query:
        return {}
    if not _REQUEST_QUERY_PATTERN.fullmatch(query):
        raise RaceResultNormalizationError(f"{path}: unsupported or malformed query")
    values: dict[str, int] = {}
    for pair in query.split("&"):
        key, value = pair.split("=", 1)
        if key in values:
            raise RaceResultNormalizationError(f"{path}: duplicate query parameter")
        values[key] = _integer(value, f"{path}.{key}", 1 if key == "limit" else 0)
    return values


def _scope_from_prepared(context: PreparedRequestContext) -> CallerRequestScope:
    if not isinstance(context.source_name, str) or not _SOURCE_NAME_PATTERN.fullmatch(
        context.source_name
    ):
        raise RaceResultNormalizationError(
            "request_context.source_name: expected a non-secret source identifier"
        )
    if not isinstance(context.path, str):
        raise RaceResultNormalizationError("request_context.path: expected a path")
    match = _REQUEST_PATH_PATTERN.fullmatch(context.path)
    if match is None:
        raise RaceResultNormalizationError(
            "request_context.path: expected an explicit single-race results path"
        )
    season = _integer(match.group("season"), "request_context.path.season", 1)
    round_number = _integer(match.group("round"), "request_context.path.round", 1)
    query = _request_query(context.query, "request_context.query")
    return CallerRequestScope(
        source_name=context.source_name,
        path=context.path,
        query=context.query,
        season=season,
        round=round_number,
        requested_limit=query.get("limit"),
        requested_offset=query.get("offset"),
    )


def _validate_response_url(value: object, scope: CallerRequestScope) -> None:
    if not isinstance(value, str) or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value
    ):
        raise RaceResultNormalizationError("MRData.url: expected an absolute URL")
    try:
        url = urlsplit(value)
        hostname = url.hostname
        _ = url.port
    except ValueError:
        raise RaceResultNormalizationError("MRData.url: invalid URL") from None
    if (
        url.scheme not in ("http", "https")
        or not hostname
        or url.username is not None
        or url.password is not None
        or url.fragment
    ):
        raise RaceResultNormalizationError(
            "MRData.url: expected an HTTP(S) URL without credentials or fragment"
        )
    if url.path != scope.path:
        raise RaceResultNormalizationError(
            "MRData.url: path does not match request_context.path"
        )
    if url.query:
        response_query = _request_query(url.query, "MRData.url.query")
        request_query = _request_query(scope.query, "request_context.query")
        if any(
            request_query.get(key) != value for key, value in response_query.items()
        ):
            raise RaceResultNormalizationError(
                "MRData.url.query: does not match request_context.query"
            )


def _validate_table_number(
    value: object,
    table_path: str,
    race_number: int,
    race_path: str,
    *,
    relative_tokens: tuple[str, ...],
) -> None:
    expected = (
        f"{table_path}: expected a positive integer or supported selector "
        f"({', '.join(relative_tokens)})"
    )
    if isinstance(value, str):
        if value in relative_tokens:
            return
        if not value.isascii() or not value.isdecimal():
            raise RaceResultNormalizationError(expected)
        number: int | float = _integer(value, table_path, 1)
    elif isinstance(value, bool):
        raise RaceResultNormalizationError(expected)
    elif isinstance(value, int) or (isinstance(value, float) and value.is_integer()):
        number = value
    else:
        raise RaceResultNormalizationError(expected)
    if number < 1:
        raise RaceResultNormalizationError(expected)
    if number != race_number:
        raise RaceResultNormalizationError(f"{table_path}: does not match {race_path}")


def _points(value: object, path: str) -> Decimal:
    text = _text(value, path)
    if not _POINTS_PATTERN.fullmatch(text):
        raise RaceResultNormalizationError(f"{path}: expected a finite decimal string")
    try:
        points = Decimal(text)
    except InvalidOperation as exc:
        raise RaceResultNormalizationError(
            f"{path}: expected a decimal string"
        ) from exc
    if not points.is_finite():
        raise RaceResultNormalizationError(f"{path}: expected a finite decimal value")
    return points


def _position(value: object, path: str) -> int:
    return _integer(value, path, 0)


def _date(value: object, path: str) -> date:
    text = _text(value, path)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as exc:
        raise RaceResultNormalizationError(f"{path}: expected an ISO date") from exc
    if parsed.isoformat() != text:
        raise RaceResultNormalizationError(f"{path}: expected an ISO date")
    return parsed


def _circuit(value: object, path: str) -> Circuit:
    data = _object(value, path)
    return Circuit(
        source_id=_observe(data, "circuitId", path, _text),
        name=_observe(data, "circuitName", path, _text),
    )


def _constructor(value: object, path: str) -> Constructor:
    data = _object(value, path)
    return Constructor(
        source_id=_observe(data, "constructorId", path, _text),
        name=_observe(data, "name", path, _text),
    )


def _result(value: object, path: str) -> RaceResult:
    data = _object(value, path)
    driver_path = f"{path}.Driver"
    driver = _object(_required(data, "Driver", path), driver_path)
    return RaceResult(
        driver_source_id=_text(
            _required(driver, "driverId", driver_path), f"{driver_path}.driverId"
        ),
        driver_given_name=_observe(driver, "givenName", driver_path, _text),
        driver_family_name=_observe(driver, "familyName", driver_path, _text),
        constructor=_observe(data, "Constructor", path, _constructor),
        position=_observe(data, "position", path, _position),
        position_text=_observe(data, "positionText", path, _text),
        points=_observe(data, "points", path, _points),
        status=_observe(data, "status", path, _text),
    )


def normalize_race_results(
    payload: object,
    *,
    provenance: SourceProvenance,
    request_context: PreparedRequestContext | None = None,
) -> RaceEvent:
    """Normalize one race response; caller scope is not proof of coverage."""
    if not isinstance(provenance, SourceProvenance):
        raise RaceResultNormalizationError("provenance: expected source provenance")
    _text(provenance.source_name, "provenance.source_name")
    if (
        not isinstance(provenance.retrieved_at, datetime)
        or provenance.retrieved_at.utcoffset() is None
    ):
        raise RaceResultNormalizationError(
            "provenance.retrieved_at: expected a timezone-aware datetime"
        )
    scope = None
    if request_context is not None:
        if not isinstance(request_context, PreparedRequestContext):
            raise RaceResultNormalizationError(
                "request_context: expected prepared request context"
            )
        scope = _scope_from_prepared(request_context)
        if scope.source_name != provenance.source_name:
            raise RaceResultNormalizationError(
                "request_context.source_name: does not match provenance.source_name"
            )

    root = _object(payload, "response")
    mrdata = _object(_required(root, "MRData", "response"), "MRData")
    if "series" in mrdata and mrdata["series"] != "f1":
        raise RaceResultNormalizationError("MRData.series: expected f1")
    offset = _integer(_required(mrdata, "offset", "MRData"), "MRData.offset", 0)
    total = _integer(_required(mrdata, "total", "MRData"), "MRData.total", 0)
    limit = _integer(_required(mrdata, "limit", "MRData"), "MRData.limit", 0)
    table_path = "MRData.RaceTable"
    table = _object(_required(mrdata, "RaceTable", "MRData"), table_path)
    for field in ("constructorId", "driverId", "grid", "position", "status", "fastest"):
        if field in table:
            raise RaceResultNormalizationError(
                f"{table_path}.{field}: filtered result responses are not supported"
            )
    races_path = f"{table_path}.Races"
    races = _array(_required(table, "Races", table_path), races_path)
    if len(races) != 1:
        raise RaceResultNormalizationError(f"{races_path}: expected exactly one race")

    race_path = f"{races_path}[0]"
    race = _object(races[0], race_path)
    season_text = _text(_required(race, "season", race_path), f"{race_path}.season")
    round_text = _text(_required(race, "round", race_path), f"{race_path}.round")
    race_season = _integer(season_text, f"{race_path}.season", 1)
    race_round = _integer(round_text, f"{race_path}.round", 1)
    if "season" in table:
        _validate_table_number(
            table["season"],
            f"{table_path}.season",
            race_season,
            f"{race_path}.season",
            relative_tokens=("current",),
        )
    if "round" in table:
        _validate_table_number(
            table["round"],
            f"{table_path}.round",
            race_round,
            f"{race_path}.round",
            relative_tokens=("last", "next"),
        )
    if scope is not None:
        if table.get("season") == "current" or table.get("round") in ("last", "next"):
            raise RaceResultNormalizationError(
                "MRData.RaceTable: relative selectors cannot be checked against request context"
            )
        if scope.season != race_season or scope.round != race_round:
            raise RaceResultNormalizationError(
                "request_context.path: event does not match the response"
            )
        if scope.requested_limit is not None and scope.requested_limit != limit:
            raise RaceResultNormalizationError(
                "request_context.query.limit: does not match MRData.limit"
            )
        if scope.requested_offset is not None and scope.requested_offset != offset:
            raise RaceResultNormalizationError(
                "request_context.query.offset: does not match MRData.offset"
            )
        if "url" in mrdata:
            _validate_response_url(mrdata["url"], scope)
    results_path = f"{race_path}.Results"
    results = _array(_required(race, "Results", race_path), results_path)
    if offset != 0 or len(results) != total or len(results) > limit:
        raise RaceResultNormalizationError(
            "MRData: expected a complete, unpaginated race result"
        )

    circuit = _observe(race, "Circuit", race_path, _circuit)
    table_circuit_id = table.get("circuitId")
    if (
        isinstance(table_circuit_id, str)
        and isinstance(circuit, Reported)
        and isinstance(circuit.value.source_id, Reported)
        and table_circuit_id != circuit.value.source_id.value
    ):
        raise RaceResultNormalizationError(
            f"{table_path}.circuitId: does not match {race_path}.Circuit.circuitId"
        )
    return RaceEvent(
        season=Season(race_season, source_year_text=season_text),
        round=race_round,
        source_round_text=round_text,
        name=_observe(race, "raceName", race_path, _text),
        date=_observe(race, "date", race_path, _date),
        circuit=circuit,
        results=tuple(
            _result(result, f"{results_path}[{index}]")
            for index, result in enumerate(results)
        ),
        provenance=provenance,
        caller_request_scope=scope,
    )
