"""Unit tests for the condition pack endpoints and registry (AC-019, AC-020)."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.condition_pack import registry
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.condition_pack.schema import PackError


@pytest.fixture
def pack_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    path = tmp_path / "pack.yaml"
    path.write_text(DEFAULT_PACK_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setenv("CONDITION_PACK_PATH", str(path))
    registry.clear_active()
    yield path
    registry.clear_active()


def test_ac019_reload_then_active_returns_name_version_checksum(
    auth_client: TestClient, pack_file: Path
) -> None:
    r = auth_client.post("/api/condition-pack/reload")
    assert r.status_code == 200, r.text
    assert r.json()["name"] == "axspa" and r.json()["changed"] is True
    a = auth_client.get("/api/condition-pack/active")
    assert a.status_code == 200
    assert a.json()["checksum"] == r.json()["checksum"]
    assert auth_client.post("/api/condition-pack/reload").json()["changed"] is False


def test_ac019_active_without_a_pack_is_404(auth_client: TestClient, pack_file: Path) -> None:
    assert auth_client.get("/api/condition-pack/active").status_code == 404


def test_ac020_rejected_reload_names_the_line_and_keeps_the_previous_pack(
    auth_client: TestClient, pack_file: Path
) -> None:
    good = auth_client.post("/api/condition-pack/reload").json()
    pack_file.write_text(pack_file.read_text().replace("high: 60", "high: 600"))
    r = auth_client.post("/api/condition-pack/reload")
    assert r.status_code == 422
    assert "tiers.high" in r.text and "line" in r.text
    assert auth_client.get("/api/condition-pack/active").json()["checksum"] == good["checksum"]


def test_ac020_missing_file_is_404(auth_client: TestClient, pack_file: Path) -> None:
    pack_file.unlink()
    assert auth_client.post("/api/condition-pack/reload").status_code == 404


def test_ac020_registry_keeps_previous_pack_when_load_raises(pack_file: Path) -> None:
    first, _ = registry.reload_pack()
    pack_file.write_text("name: x\n")
    with pytest.raises(PackError):
        registry.reload_pack()
    assert registry.active_pack() is first


def test_endpoints_refuse_without_a_session(client: TestClient) -> None:
    assert client.get("/api/condition-pack/active").status_code == 401
