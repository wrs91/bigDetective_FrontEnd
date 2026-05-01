from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.repository import RuleRepository


client = TestClient(app)


def test_list_seed_rules() -> None:
    response = client.get("/api/rules")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] >= 3
    assert any(item["scene"] == "bundle_offer" for item in payload["items"])


def test_get_meta() -> None:
    response = client.get("/api/meta")
    assert response.status_code == 200
    payload = response.json()
    assert "channel" in payload["supported_fields"]
    assert "fare_discount" in payload["action_types"]


def test_evaluate_airline_offer_rules() -> None:
    response = client.post(
        "/api/evaluate",
        json={
            "channel": "direct_web",
            "market": "CN",
            "origin": "PVG",
            "destination": "LHR",
            "trip_type": "international",
            "cabin": "business",
            "fare_family": "flex",
            "member_tier": "gold",
            "booking_days_before_departure": 45,
            "passenger_type": "adult",
            "passenger_count": 1,
            "basket_total": 8200,
            "currency": "CNY",
            "route_group": "long_haul",
            "corporate_account": False,
            "itinerary_tags": ["premium", "vip"],
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["matched_rule_ids"]
    labels = [action["label"] for action in payload["actions"]]
    assert any("公务舱优选礼包" in label for label in labels)
    assert any("matched" in trace or "not matched" in trace for trace in payload["trace"])


def test_create_update_and_delete_rule(tmp_path: Path) -> None:
    repository = RuleRepository(
        data_file=tmp_path / "rules.json",
        seed_file=Path("/workspace/app/data/seed_rules.json"),
    )
    original_repository = app.state.repository
    app.state.repository = repository

    try:
        create_response = client.post(
            "/api/rules",
            json={
                "name": "Corporate traveler lounge pass",
                "description": "Offer lounge access to premium corporate direct bookings.",
                "scene": "corporate_offer",
                "enabled": True,
                "priority": 75,
                "condition_group": {
                    "logic": "all",
                    "conditions": [
                        {"field": "channel", "operator": "eq", "value": "direct_web"},
                        {"field": "cabin", "operator": "eq", "value": "business"},
                    ],
                },
                "actions": [
                    {
                        "type": "ancillary_bundle",
                        "label": "Lounge Access",
                        "value": "LOUNGE-BIZ",
                    }
                ],
            },
        )
        assert create_response.status_code == 201
        created = create_response.json()

        update_response = client.put(
            f"/api/rules/{created['id']}",
            json={
                "name": created["name"],
                "description": created["description"],
                "scene": created["scene"],
                "enabled": False,
                "priority": 90,
                "condition_group": created["condition_group"],
                "actions": created["actions"],
            },
        )
        assert update_response.status_code == 200
        assert update_response.json()["enabled"] is False

        delete_response = client.delete(f"/api/rules/{created['id']}")
        assert delete_response.status_code == 204
    finally:
        app.state.repository = original_repository
