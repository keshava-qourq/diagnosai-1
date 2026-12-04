"""Timeline API (US-003): GET /api/patients/{patient_id}/timeline.

Covers the chronological merge of records, claims and intake answers (AC-006), the merged
record-plus-claim item (AC-007) and the category filter with hidden count (AC-008).
"""

from typing import Any

from fastapi.testclient import TestClient


def _get(c: TestClient, patient_id: str, categories: list[str] | None = None) -> Any:
    params: dict[str, Any] | None = None
    if categories is not None:
        params = {"category": categories, "categories": categories}
    response = c.get(f"/api/patients/{patient_id}/timeline", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _on(items: list[dict[str, Any]], date: str) -> list[dict[str, Any]]:
    return [i for i in items if i["date"].startswith(date)]


def _assert_complete(items: list[dict[str, Any]]) -> None:
    for item in items:
        assert item["date"]
        assert item["description"]
        assert item["sources"]


def test_tc068_timeline_merges_records_claims_and_intake_in_date_order(
    auth_client: TestClient,
) -> None:
    items = _get(auth_client, "P-1001")["items"]
    _assert_complete(items)

    lab = _on(items, "2020-11-05")
    claim = _on(items, "2021-02-20")
    med = _on(items, "2022-01-09")
    intake = _on(items, "2023-06-02")
    assert lab and claim and med and intake
    assert "record" in lab[0]["sources"]
    assert "claim" in claim[0]["sources"]
    assert "record" in med[0]["sources"]
    assert "intake" in intake[0]["sources"]

    dates = [i["date"] for i in items]
    assert dates == sorted(dates)
    order = [lab[0]["id"], claim[0]["id"], med[0]["id"], intake[0]["id"]]
    positions = [[i["id"] for i in items].index(x) for x in order]
    assert positions == sorted(positions)


def test_tc070_timeline_is_refused_without_a_session(client: TestClient) -> None:
    response = client.get("/api/patients/P-1001/timeline")
    assert response.status_code in (401, 403)
    body = response.text
    assert (
        "items" not in response.json()
        if response.headers.get("content-type", "").startswith("application/json")
        else "items" not in body
    )


def test_tc071_timeline_without_intake_shows_records_and_claims(
    auth_client: TestClient,
) -> None:
    items = _get(auth_client, "P-1005")["items"]
    _assert_complete(items)
    assert not [i for i in items if "intake" in i["sources"]]

    first = _on(items, "2018-04-12")
    second = _on(items, "2019-08-03")
    assert first and second
    assert "record" in first[0]["sources"]
    assert "claim" in second[0]["sources"]
    ids = [i["id"] for i in items]
    assert ids.index(first[0]["id"]) < ids.index(second[0]["id"])


def test_tc072_encounter_and_claim_line_become_one_item(auth_client: TestClient) -> None:
    items = _get(auth_client, "P-1002")["items"]
    same_day = _on(items, "2019-03-14")
    assert len(same_day) == 1
    assert "record" in same_day[0]["sources"]
    assert "claim" in same_day[0]["sources"]
    assert "back pain" in (same_day[0]["description"] + same_day[0]["category"]).lower()


def test_tc074_different_provider_stays_as_two_items(auth_client: TestClient) -> None:
    items = _get(auth_client, "P-1003")["items"]
    same_day = _on(items, "2020-07-08")
    assert len(same_day) == 2
    for item in same_day:
        assert len(item["sources"]) == 1
    assert sorted(s for i in same_day for s in i["sources"]) == ["claim", "record"]


def test_tc075_different_dates_stay_as_two_items(auth_client: TestClient) -> None:
    items = _get(auth_client, "P-1006")["items"]
    record = _on(items, "2019-03-14")
    claim = _on(items, "2019-03-21")
    assert len(record) == 1 and len(claim) == 1
    assert record[0]["sources"] == ["record"]
    assert claim[0]["sources"] == ["claim"]


def test_tc076_filter_by_one_category_shows_only_it_and_hidden_count(
    auth_client: TestClient,
) -> None:
    body = _get(auth_client, "P-1004", ["laboratory"])
    assert len(body["items"]) == 6
    assert {i["category"] for i in body["items"]} == {"laboratory"}
    assert body["hiddenCount"] == 34


def test_tc077_filter_by_several_categories_shows_all_selected(
    auth_client: TestClient,
) -> None:
    body = _get(auth_client, "P-1004", ["back pain", "imaging"])
    items = body["items"]
    assert len(items) == 17
    assert sum(1 for i in items if i["category"] == "back pain") == 9
    assert sum(1 for i in items if i["category"] == "imaging") == 8
    dates = [i["date"] for i in items]
    assert dates == sorted(dates)
    assert body["hiddenCount"] == 23


def test_tc078_filter_by_a_category_with_no_items_hides_everything(
    auth_client: TestClient,
) -> None:
    body = _get(auth_client, "P-1007", ["eye"])
    assert body["items"] == []
    assert body["hiddenCount"] == 12
