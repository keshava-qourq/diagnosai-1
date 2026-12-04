"""Timeline source tags and source detail (US-004): AC-009 to AC-012."""

import json
from typing import Any

from fastapi.testclient import TestClient

PATIENT = "P-1001"
BUNDLE = "synthetic-bundle-P1001.json"
CLAIMS = "synthetic-claims-P1001.csv"


def _load(c: TestClient) -> None:
    r = c.post("/api/ingest/bundles", json={"s3Keys": [BUNDLE]})
    assert r.status_code == 200, r.text
    r = c.post("/api/ingest/claims", json={"s3Key": CLAIMS})
    assert r.status_code == 200, r.text


def _timeline(c: TestClient) -> list[dict[str, Any]]:
    r = c.get(f"/api/patients/{PATIENT}/timeline")
    assert r.status_code == 200, r.text
    return r.json()["items"]


def _find(items: list[dict[str, Any]], date: str, word: str) -> dict[str, Any]:
    found = [
        i
        for i in items
        if i["date"].startswith(date) and word in (i["description"] + " " + i["category"]).lower()
    ]
    assert len(found) == 1, f"expected one {word} item on {date}, got {found}"
    return found[0]


def _link(item: dict[str, Any], tag: str) -> dict[str, Any]:
    links = [link for link in item["sourceLinks"] if link["tag"] == tag]
    assert len(links) == 1, item
    return links[0]


def _source(c: TestClient, link: dict[str, Any]) -> Any:
    r = c.get(f"/api/sources/{link['sourceType']}/{link['sourceRefId']}")
    assert r.status_code == 200, r.text
    return r.json()


def test_tc090_record_item_is_tagged_record_and_resolves_to_its_resource(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    item = _find(_timeline(auth_client), "2022-06-14", "crp")
    assert item["sources"] == ["record"]
    assert [link["tag"] for link in item["sourceLinks"]] == ["Record"]
    detail = _source(auth_client, _link(item, "Record"))
    assert detail["sourceTag"] == "Record"
    assert detail["sourceType"] == "record"
    assert str(detail["date"]).startswith("2022-06-14")
    assert "crp" in json.dumps(detail["rawValues"]).lower()


def test_tc092_timeline_refused_without_a_session(client: TestClient) -> None:
    r = client.get(f"/api/patients/{PATIENT}/timeline")
    assert r.status_code in (401, 403)
    assert "items" not in r.text


def test_tc093_unknown_source_reference_is_not_resolved(auth_client: TestClient) -> None:
    _load(auth_client)
    item = _find(_timeline(auth_client), "2022-06-14", "crp")
    link = _link(item, "Record")
    r = auth_client.get(f"/api/sources/{link['sourceType']}/NOT-A-REAL-REF-999")
    assert r.status_code == 404, r.text
    assert "rawValues" not in r.text


def test_tc094_claim_only_item_is_tagged_insurance_claim_and_resolves(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    item = _find(_timeline(auth_client), "2023-02-02", "mri")
    assert item["sources"] == ["claim"]
    assert "record" not in item["sources"]
    assert [link["tag"] for link in item["sourceLinks"]] == ["Insurance claim"]
    detail = _source(auth_client, _link(item, "Insurance claim"))
    assert detail["sourceTag"] == "Insurance claim"
    assert detail["sourceType"] == "claim"
    assert str(detail["date"]).startswith("2023-02-02")


def test_tc096_saved_intake_answer_is_you_told_us_and_resolves(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    issued = auth_client.post(
        f"/api/patients/{PATIENT}/links", json={"kind": "invite", "expiresInHours": 168}
    )
    assert issued.status_code == 201, issued.text
    tok = issued.json()["token"]
    saved = auth_client.post(
        f"/api/portal/{tok}/intake/answers",
        json={"questionId": "morning-stiffness", "answer": "Yes"},
    )
    assert saved.status_code == 200, saved.text

    items = _timeline(auth_client)
    found = [
        i for i in items if "intake" in i["sources"] and "stiffness" in i["description"].lower()
    ]
    assert len(found) == 1, found
    item = found[0]
    assert [link["tag"] for link in item["sourceLinks"]] == ["You told us"]
    detail = _source(auth_client, _link(item, "You told us"))
    assert detail["sourceTag"] == "You told us"
    assert detail["sourceType"] == "intake"
    assert "morning stiffness" in (detail["question"] or "").lower()
    assert detail["answer"] == "Yes"


def test_tc098_merged_item_carries_both_tags_and_both_links_resolve(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    items = _timeline(auth_client)
    item = _find(items, "2022-05-05", "physio")
    assert "record" in item["sources"] and "claim" in item["sources"]
    assert sorted(link["tag"] for link in item["sourceLinks"]) == ["Insurance claim", "Record"]

    record = _source(auth_client, _link(item, "Record"))
    assert record["sourceTag"] == "Record"
    assert str(record["date"]).startswith("2022-05-05")

    claim = _source(auth_client, _link(item, "Insurance claim"))
    assert claim["sourceTag"] == "Insurance claim"
    assert str(claim["date"]).startswith("2022-05-05")
