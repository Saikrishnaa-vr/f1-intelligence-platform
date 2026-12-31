import json
from copy import deepcopy
from dataclasses import FrozenInstanceError
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from f1_platform.domain import (
    CallerRequestScope,
    Circuit,
    Constructor,
    NotReported,
    RaceEvent,
    RaceResult,
    Reported,
    ReportedWithoutValue,
    Season,
    SourceProvenance,
)
from f1_platform.jolpica import (
    PreparedRequestContext,
    RaceResultNormalizationError,
    normalize_race_results,
)

RETRIEVED_AT = datetime(2026, 12, 31, 8, 0, tzinfo=UTC)
PROVENANCE = SourceProvenance(source_name="jolpica", retrieved_at=RETRIEVED_AT)


@pytest.fixture
def payload() -> dict[str, Any]:
    fixture = Path(__file__).parent / "fixtures" / "jolpica_race_results.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


@pytest.fixture
def request_context() -> PreparedRequestContext:
    return PreparedRequestContext(
        source_name="jolpica",
        path="/ergast/f1/2021/9/results/",
        query="limit=30&offset=0",
    )


def test_normalizes_finished_and_non_finished_results(payload: dict[str, Any]) -> None:
    assert normalize_race_results(payload, provenance=PROVENANCE) == RaceEvent(
        season=Season(year=2021, source_year_text="2021"),
        round=9,
        source_round_text="9",
        name=Reported("Example Grand Prix", "Example Grand Prix"),
        date=Reported(date(2021, 7, 4), "2021-07-04"),
        circuit=Reported(
            Circuit(
                source_id=Reported("example_circuit", "example_circuit"),
                name=Reported("Example Circuit", "Example Circuit"),
            )
        ),
        results=(
            RaceResult(
                driver_source_id="driver_one",
                driver_given_name=Reported("Alex", "Alex"),
                driver_family_name=Reported("Example", "Example"),
                constructor=Reported(
                    Constructor(
                        source_id=Reported("team_one", "team_one"),
                        name=Reported("Example Team", "Example Team"),
                    )
                ),
                position=Reported(1, "1"),
                position_text=Reported("1", "1"),
                points=Reported(Decimal(25), "25"),
                status=Reported("Finished", "Finished"),
            ),
            RaceResult(
                driver_source_id="driver_two",
                driver_given_name=Reported("Sam", "Sam"),
                driver_family_name=Reported("Example", "Example"),
                constructor=Reported(
                    Constructor(
                        source_id=Reported("team_two", "team_two"),
                        name=Reported("Second Team", "Second Team"),
                    )
                ),
                position=Reported(2, "2"),
                position_text=Reported("R", "R"),
                points=Reported(Decimal("0.5"), "0.5"),
                status=Reported("Engine", "Engine"),
            ),
        ),
        provenance=PROVENANCE,
    )


def test_empty_results_are_preserved(payload: dict[str, Any]) -> None:
    payload["MRData"]["total"] = "0"
    payload["MRData"]["RaceTable"]["Races"][0]["Results"] = []

    assert normalize_race_results(payload, provenance=PROVENANCE).results == ()


def test_preserves_source_reported_zero_position(payload: dict[str, Any]) -> None:
    result = payload["MRData"]["RaceTable"]["Races"][0]["Results"][1]
    result["position"] = "0"
    result["positionText"] = "R"

    normalized = normalize_race_results(payload, provenance=PROVENANCE)

    assert normalized.results[1].position == Reported(0, "0")
    assert normalized.results[1].position_text == Reported("R", "R")


@pytest.mark.parametrize("table_season", ["2022", 2022, 2022.0])
def test_rejects_conflicting_table_season(
    payload: dict[str, Any], table_season: str | float
) -> None:
    payload["MRData"]["RaceTable"]["season"] = table_season
    with pytest.raises(
        RaceResultNormalizationError, match=r"RaceTable\.season.*Races\[0\]\.season"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


@pytest.mark.parametrize("table_season", [None, "current", "002021", 2021, 2021.0])
def test_accepts_absent_special_or_matching_table_season(
    payload: dict[str, Any], table_season: str | float | None
) -> None:
    table = payload["MRData"]["RaceTable"]
    if table_season is None:
        del table["season"]
    else:
        table["season"] = table_season

    assert normalize_race_results(payload, provenance=PROVENANCE).season == Season(
        2021, source_year_text="2021"
    )


@pytest.mark.parametrize("table_round", ["10", 10])
def test_rejects_conflicting_table_round(
    payload: dict[str, Any], table_round: str | int
) -> None:
    payload["MRData"]["RaceTable"]["round"] = table_round
    with pytest.raises(
        RaceResultNormalizationError, match=r"RaceTable\.round.*Races\[0\]\.round"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


@pytest.mark.parametrize("table_round", [None, "last", "next", "009", 9])
def test_accepts_absent_special_or_matching_table_round(
    payload: dict[str, Any], table_round: str | int | None
) -> None:
    table = payload["MRData"]["RaceTable"]
    if table_round is None:
        del table["round"]
    else:
        table["round"] = table_round

    assert normalize_race_results(payload, provenance=PROVENANCE).round == 9


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("season", True),
        ("season", {}),
        ("season", []),
        ("season", None),
        ("season", ""),
        ("season", "last"),
        ("season", "2021.0"),
        ("season", 2021.5),
        ("season", float("nan")),
        ("season", float("inf")),
        ("season", 0),
        ("round", False),
        ("round", {}),
        ("round", []),
        ("round", None),
        ("round", ""),
        ("round", "current"),
        ("round", "9.0"),
        ("round", 9.5),
        ("round", float("nan")),
        ("round", float("inf")),
        ("round", -1),
    ],
)
def test_rejects_malformed_table_selectors(
    payload: dict[str, Any], field: str, value: object
) -> None:
    payload["MRData"]["RaceTable"][field] = value
    with pytest.raises(
        RaceResultNormalizationError, match=rf"MRData\.RaceTable\.{field}.*expected"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


@pytest.mark.parametrize("field", ["season", "round"])
def test_rejects_zero_string_table_selector(
    payload: dict[str, Any], field: str
) -> None:
    payload["MRData"]["RaceTable"][field] = "0"
    with pytest.raises(
        RaceResultNormalizationError, match=rf"MRData\.RaceTable\.{field}.*at least 1"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


@pytest.mark.parametrize(
    "filter_field",
    ["constructorId", "driverId", "grid", "position", "status", "fastest"],
)
def test_rejects_filtered_result_rows(
    payload: dict[str, Any], filter_field: str
) -> None:
    table = payload["MRData"]["RaceTable"]
    table[filter_field] = "1"
    payload["MRData"]["total"] = "1"
    table["Races"][0]["Results"] = table["Races"][0]["Results"][:1]

    with pytest.raises(
        RaceResultNormalizationError, match=rf"RaceTable\.{filter_field}"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_rejects_non_f1_series(payload: dict[str, Any]) -> None:
    payload["MRData"]["series"] = "f2"
    with pytest.raises(RaceResultNormalizationError, match=r"MRData\.series"):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_accepts_f1_series_and_circuit_selection(payload: dict[str, Any]) -> None:
    payload["MRData"]["series"] = "f1"
    payload["MRData"]["RaceTable"]["circuitId"] = "example_circuit"
    assert normalize_race_results(payload, provenance=PROVENANCE).round == 9


def test_rejects_conflicting_circuit_selection(payload: dict[str, Any]) -> None:
    payload["MRData"]["RaceTable"]["circuitId"] = "another_circuit"
    with pytest.raises(
        RaceResultNormalizationError, match=r"RaceTable\.circuitId.*Circuit\.circuitId"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_missing_optional_values_differ_from_reported_unknown(
    payload: dict[str, Any],
) -> None:
    results = payload["MRData"]["RaceTable"]["Races"][0]["Results"]
    del results[0]["status"]
    del results[0]["Constructor"]
    results[1]["status"] = "Unknown"
    del results[1]["Constructor"]["constructorId"]

    first, second = normalize_race_results(payload, provenance=PROVENANCE).results
    assert first.status == NotReported()
    assert first.constructor == NotReported()
    assert second.status == Reported("Unknown", "Unknown")
    assert second.constructor == Reported(
        Constructor(
            source_id=NotReported(),
            name=Reported("Second Team", "Second Team"),
        )
    )


@pytest.mark.parametrize(
    ("source_field", "domain_field"),
    [
        ("position", "position"),
        ("positionText", "position_text"),
        ("points", "points"),
        ("status", "status"),
    ],
)
def test_distinguishes_omitted_and_null_result_fields(
    payload: dict[str, Any], source_field: str, domain_field: str
) -> None:
    results = payload["MRData"]["RaceTable"]["Races"][0]["Results"]
    del results[0][source_field]
    results[1][source_field] = None

    first, second = normalize_race_results(payload, provenance=PROVENANCE).results
    assert getattr(first, domain_field) == NotReported()
    assert getattr(second, domain_field) == ReportedWithoutValue()
    assert first.classification == second.classification == "unknown"


def test_distinguishes_constructor_absence_null_and_nested_fields(
    payload: dict[str, Any],
) -> None:
    results = payload["MRData"]["RaceTable"]["Races"][0]["Results"]
    del results[0]["Constructor"]
    results[1]["Constructor"] = None
    first, second = normalize_race_results(payload, provenance=PROVENANCE).results
    assert first.constructor == NotReported()
    assert second.constructor == ReportedWithoutValue()

    results[1]["Constructor"] = {"constructorId": None}
    second = normalize_race_results(payload, provenance=PROVENANCE).results[1]
    assert second.constructor == Reported(
        Constructor(source_id=ReportedWithoutValue(), name=NotReported())
    )


@pytest.mark.parametrize(
    ("source_field", "domain_field"),
    [("givenName", "driver_given_name"), ("familyName", "driver_family_name")],
)
def test_distinguishes_omitted_and_null_driver_names(
    payload: dict[str, Any], source_field: str, domain_field: str
) -> None:
    results = payload["MRData"]["RaceTable"]["Races"][0]["Results"]
    del results[0]["Driver"][source_field]
    results[1]["Driver"][source_field] = None

    first, second = normalize_race_results(payload, provenance=PROVENANCE).results
    assert getattr(first, domain_field) == NotReported()
    assert getattr(second, domain_field) == ReportedWithoutValue()


def test_rejects_null_driver_identifier_without_guessing(
    payload: dict[str, Any],
) -> None:
    payload["MRData"]["RaceTable"]["Races"][0]["Results"][0]["Driver"][
        "driverId"
    ] = None
    with pytest.raises(RaceResultNormalizationError, match=r"Driver\.driverId"):
        normalize_race_results(payload, provenance=PROVENANCE)


@pytest.mark.parametrize(
    ("source_field", "domain_field"),
    [("raceName", "name"), ("date", "date"), ("Circuit", "circuit")],
)
def test_distinguishes_omitted_and_null_event_fields(
    payload: dict[str, Any], source_field: str, domain_field: str
) -> None:
    race = payload["MRData"]["RaceTable"]["Races"][0]
    del race[source_field]
    absent = normalize_race_results(payload, provenance=PROVENANCE)
    race[source_field] = None
    null = normalize_race_results(payload, provenance=PROVENANCE)

    assert getattr(absent, domain_field) == NotReported()
    assert getattr(null, domain_field) == ReportedWithoutValue()


def test_preserves_unavailable_circuit_id_without_guessing(
    payload: dict[str, Any],
) -> None:
    table = payload["MRData"]["RaceTable"]
    table["circuitId"] = "example_circuit"
    circuit = table["Races"][0]["Circuit"]
    circuit["circuitId"] = None
    del circuit["circuitName"]

    event = normalize_race_results(payload, provenance=PROVENANCE)
    assert event.circuit == Reported(
        Circuit(source_id=ReportedWithoutValue(), name=NotReported())
    )
    assert event.coverage == "unverified"


@pytest.mark.parametrize("text", ["0", "0.5000", "-1.5", "1e-07"])
def test_preserves_finite_points_text(payload: dict[str, Any], text: str) -> None:
    payload["MRData"]["RaceTable"]["Races"][0]["Results"][0]["points"] = text
    result = normalize_race_results(payload, provenance=PROVENANCE).results[0]
    assert result.points == Reported(Decimal(text), text)


@pytest.mark.parametrize("text", ["1_0", " 25 ", "NaN", "Infinity", "+1", ".5", "1."])
def test_rejects_nonconforming_points_text(payload: dict[str, Any], text: str) -> None:
    payload["MRData"]["RaceTable"]["Races"][0]["Results"][0]["points"] = text
    with pytest.raises(RaceResultNormalizationError, match=r"Results\[0\]\.points"):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_preserves_source_facts_without_mutating_the_payload(
    payload: dict[str, Any],
) -> None:
    race = payload["MRData"]["RaceTable"]["Races"][0]
    race.update(season="002021", round="0009")
    result = race["Results"][0]
    result.update(position="000", points="0.5000", status="Unknown")
    original = deepcopy(payload)

    event = normalize_race_results(payload, provenance=PROVENANCE)

    assert payload == original
    assert event.season == Season(2021, source_year_text="002021")
    assert event.round == 9
    assert event.source_round_text == "0009"
    assert event.results[0].position == Reported(0, "000")
    assert event.results[0].points == Reported(Decimal("0.5000"), "0.5000")
    assert event.results[0].status == Reported("Unknown", "Unknown")
    assert event.results[0].classification == "unknown"
    assert event.coverage == "unverified"


def test_coverage_is_unverified_when_filter_metadata_is_absent(
    payload: dict[str, Any],
) -> None:
    table = payload["MRData"]["RaceTable"]
    table["Races"][0]["Results"] = table["Races"][0]["Results"][:1]
    payload["MRData"]["total"] = "1"
    assert (
        normalize_race_results(payload, provenance=PROVENANCE).coverage == "unverified"
    )


def test_missing_request_context_remains_unattested(payload: dict[str, Any]) -> None:
    payload["MRData"]["url"] = "/not-used-without-context"
    event = normalize_race_results(payload, provenance=PROVENANCE)
    assert event.caller_request_scope is None
    assert event.coverage == "unverified"


def test_consistent_prepared_request_is_only_a_caller_assertion(
    payload: dict[str, Any], request_context: PreparedRequestContext
) -> None:
    payload["MRData"]["url"] = "https://api.jolpi.ca/ergast/f1/2021/9/results/"
    original = deepcopy(payload)
    event = normalize_race_results(
        payload, provenance=PROVENANCE, request_context=request_context
    )

    assert payload == original
    assert event.caller_request_scope == CallerRequestScope(
        source_name="jolpica",
        path="/ergast/f1/2021/9/results/",
        query="limit=30&offset=0",
        season=2021,
        round=9,
        requested_limit=30,
        requested_offset=0,
    )
    assert event.coverage == "unverified"
    assert all(result.classification == "unknown" for result in event.results)
    assert event.caller_request_scope is not None
    for target, field, value in (
        (request_context, "path", "/changed"),
        (event.caller_request_scope, "round", 10),
    ):
        with pytest.raises(FrozenInstanceError):
            setattr(target, field, value)


@pytest.mark.parametrize(
    ("query", "limit", "offset"),
    [("", None, None), ("limit=30", 30, None), ("offset=0", None, 0)],
)
def test_omitted_request_pagination_is_not_guessed(
    payload: dict[str, Any], query: str, limit: int | None, offset: int | None
) -> None:
    context = PreparedRequestContext("jolpica", "/ergast/f1/2021/9/results/", query)
    event = normalize_race_results(
        payload, provenance=PROVENANCE, request_context=context
    )
    assert event.caller_request_scope is not None
    assert event.caller_request_scope.requested_limit == limit
    assert event.caller_request_scope.requested_offset == offset
    assert event.coverage == "unverified"


def test_compatible_mirror_can_attest_its_own_source_label(
    payload: dict[str, Any],
) -> None:
    provenance = SourceProvenance("compatible-mirror", RETRIEVED_AT)
    context = PreparedRequestContext(
        "compatible-mirror", "/ergast/f1/2021/9/results.json", "limit=30"
    )
    event = normalize_race_results(
        payload, provenance=provenance, request_context=context
    )
    assert event.caller_request_scope is not None
    assert event.caller_request_scope.source_name == "compatible-mirror"
    assert event.coverage == "unverified"


def test_numeric_metadata_compatibility_does_not_verify_coverage(
    payload: dict[str, Any], request_context: PreparedRequestContext
) -> None:
    table = payload["MRData"]["RaceTable"]
    table["season"] = "002021"
    table["round"] = "009"
    table["Races"][0].update(season="002021", round="009")

    event = normalize_race_results(
        payload, provenance=PROVENANCE, request_context=request_context
    )
    assert event.caller_request_scope is not None
    assert event.coverage == "unverified"


def test_rejects_non_context_argument(payload: dict[str, Any]) -> None:
    context: Any = {"path": "/ergast/f1/2021/9/results/"}
    with pytest.raises(RaceResultNormalizationError, match="request_context"):
        normalize_race_results(payload, provenance=PROVENANCE, request_context=context)


@pytest.mark.parametrize(
    ("path", "query", "source", "message"),
    [
        ("/ergast/f1/2022/9/results/", "limit=30&offset=0", "jolpica", "event"),
        ("/ergast/f1/2021/10/results/", "limit=30&offset=0", "jolpica", "event"),
        ("/ergast/f1/2021/9/results/", "limit=31&offset=0", "jolpica", "limit"),
        ("/ergast/f1/2021/9/results/", "limit=30&offset=1", "jolpica", "offset"),
        ("/ergast/f1/2021/9/results/", "limit=30&offset=0", "mirror", "source_name"),
    ],
)
def test_rejects_contradictory_prepared_request(
    payload: dict[str, Any], path: str, query: str, source: str, message: str
) -> None:
    context = PreparedRequestContext(source, path, query)
    with pytest.raises(RaceResultNormalizationError, match=message):
        normalize_race_results(payload, provenance=PROVENANCE, request_context=context)


@pytest.mark.parametrize(
    ("path", "query"),
    [
        ("https://user:REDACTED@example.com/ergast/f1/2021/9/results/", ""),
        ("/ergast/f1/2021/9/results/?token=REDACTED", ""),
        ("/ergast/f1/current/9/results/", ""),
        ("/ergast/f1/2021/last/results/", ""),
        ("/ergast/f1/2021/9/drivers/example/results/", ""),
        ("/ergast/f1/2021/9/sprint/", ""),
        ("/ergast/f1/2021/9/results/", "token=REDACTED"),
        ("/ergast/f1/2021/9/results/", "driverId=example"),
        ("/ergast/f1/2021/9/results/", "limit=30&limit=30"),
        ("/ergast/f1/2021/9/results/", "limit=0"),
        ("/ergast/f1/2021/9/results/", "offset=-1"),
        ("/ergast/f1/2021/9/results/", "limit=30&offset="),
    ],
)
def test_rejects_unsafe_or_unsupported_prepared_context(path: str, query: str) -> None:
    with pytest.raises(RaceResultNormalizationError) as error:
        PreparedRequestContext("jolpica", path, query)
    assert "REDACTED" not in str(error.value)


def test_rejects_credential_like_source_identifier() -> None:
    with pytest.raises(RaceResultNormalizationError) as error:
        PreparedRequestContext("jolpica?token=REDACTED", "/ergast/f1/2021/9/results/")
    assert "REDACTED" not in str(error.value)


@pytest.mark.parametrize(
    ("field", "alias"), [("season", "current"), ("round", "last"), ("round", "next")]
)
def test_relative_table_selectors_are_not_attested(
    payload: dict[str, Any],
    request_context: PreparedRequestContext,
    field: str,
    alias: str,
) -> None:
    payload["MRData"]["RaceTable"][field] = alias
    unattested = normalize_race_results(payload, provenance=PROVENANCE)
    assert unattested.caller_request_scope is None
    assert unattested.coverage == "unverified"
    with pytest.raises(RaceResultNormalizationError, match="relative selectors"):
        normalize_race_results(
            payload, provenance=PROVENANCE, request_context=request_context
        )


@pytest.mark.parametrize(
    "url",
    [
        "https://api.jolpi.ca/ergast/f1/2021/10/results/",
        "https://api.jolpi.ca/ergast/f1/2021/9/status/1/results/",
        "https://user:REDACTED@api.jolpi.ca/ergast/f1/2021/9/results/",
        "https://api.jolpi.ca/ergast/f1/2021/9/results/?token=REDACTED",
        "https://api.jolpi.ca/ergast/f1/2021/9/results/?limit=31",
        "https://api.jolpi.ca/ergast/f1/2021/9/results/?limit=30&limit=30",
        "https://api.jolpi.ca/ergast/f1/2021/9/results/#fragment",
        "https://api.jolpi.ca/ergast/f1/2021/9/results/\n",
        "https://api.jolpi.ca:notaport/ergast/f1/2021/9/results/",
        "ftp://api.jolpi.ca/ergast/f1/2021/9/results/",
        "/ergast/f1/2021/9/results/",
    ],
)
def test_rejects_conflicting_or_credential_bearing_response_url(
    payload: dict[str, Any], request_context: PreparedRequestContext, url: str
) -> None:
    payload["MRData"]["url"] = url
    with pytest.raises(RaceResultNormalizationError, match="MRData.url") as error:
        normalize_race_results(
            payload, provenance=PROVENANCE, request_context=request_context
        )
    assert "REDACTED" not in str(error.value)


def test_accepts_matching_response_url_query(
    payload: dict[str, Any], request_context: PreparedRequestContext
) -> None:
    payload["MRData"]["url"] = "https://api.jolpi.ca/ergast/f1/2021/9/results/?offset=0"
    event = normalize_race_results(
        payload, provenance=PROVENANCE, request_context=request_context
    )
    assert event.caller_request_scope is not None
    assert event.coverage == "unverified"


@pytest.mark.parametrize(
    ("section", "key", "value", "message"),
    [
        ("race", "round", None, "round"),
        ("race", "date", "2021-02-30", "date"),
        ("result", "positionText", "", "positionText"),
        ("result", "points", "NaN", "points"),
        ("driver", "driverId", None, "driverId"),
        ("driver", "givenName", 123, "givenName"),
    ],
)
def test_rejects_malformed_required_fields(
    payload: dict[str, Any], section: str, key: str, value: object, message: str
) -> None:
    race = payload["MRData"]["RaceTable"]["Races"][0]
    result = race["Results"][1]
    target = {"race": race, "result": result, "driver": result["Driver"]}[section]
    if value is None:
        del target[key]
    else:
        target[key] = value

    with pytest.raises(RaceResultNormalizationError, match=message):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_rejects_malformed_result_row_with_its_index(payload: dict[str, Any]) -> None:
    payload["MRData"]["RaceTable"]["Races"][0]["Results"][1] = None
    with pytest.raises(
        RaceResultNormalizationError, match=r"Results\[1\]: expected an object"
    ):
        normalize_race_results(payload, provenance=PROVENANCE)


@pytest.mark.parametrize(
    ("field", "value"), [("offset", "1"), ("total", "3"), ("limit", "1")]
)
def test_rejects_incomplete_or_inconsistent_pages(
    payload: dict[str, Any], field: str, value: str
) -> None:
    payload["MRData"][field] = value
    with pytest.raises(RaceResultNormalizationError, match="complete, unpaginated"):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_requires_one_identifiable_race(payload: dict[str, Any]) -> None:
    payload["MRData"]["RaceTable"]["Races"] = []
    with pytest.raises(RaceResultNormalizationError, match="exactly one race"):
        normalize_race_results(payload, provenance=PROVENANCE)


def test_requires_timezone_aware_retrieval_time(payload: dict[str, Any]) -> None:
    with pytest.raises(RaceResultNormalizationError, match="timezone-aware"):
        normalize_race_results(
            payload, provenance=SourceProvenance("jolpica", datetime(2026, 12, 31))
        )


def test_preserves_the_actual_compatible_source(payload: dict[str, Any]) -> None:
    provenance = SourceProvenance("compatible-mirror", RETRIEVED_AT)
    assert (
        normalize_race_results(payload, provenance=provenance).provenance == provenance
    )


def test_requires_source_name(payload: dict[str, Any]) -> None:
    with pytest.raises(RaceResultNormalizationError, match="provenance.source_name"):
        normalize_race_results(payload, provenance=SourceProvenance("", RETRIEVED_AT))
