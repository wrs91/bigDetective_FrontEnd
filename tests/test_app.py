from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.repository import RetailRepository


client = TestClient(app)


def test_get_contracts() -> None:
    response = client.get("/api/contracts")
    assert response.status_code == 200
    payload = response.json()
    assert "新零售产品管理" in payload["focus_modules"]
    assert len(payload["contracts"]) >= 2
    assert payload["contracts"][0]["source_module"] == "新零售产品管理"
    assert payload["sample_preview_request"]["channel"] == "direct_app"


def test_list_seed_products() -> None:
    response = client.get("/api/products")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] >= 4
    assert any(item["category"] == "fare" for item in payload["items"])


def test_preview_packaging() -> None:
    response = client.post(
        "/api/packaging/preview",
        json={
            "request_id": "PKG-001",
            "channel": "direct_web",
            "activity_code": "SPRING_FAMILY",
            "traveler_profile": "business",
            "selected_product_codes": ["FARE_LITE", "SEAT_FRONT"],
            "fare_info": {
                "fare_id": "FARE-001",
                "origin": "PVG",
                "destination": "PEK",
                "cabin": "economy",
                "booking_class": "Y",
                "fare_family": "flex",
                "base_fare": 1280,
                "taxes": 220,
                "total_fare": 1500,
                "currency": "CNY"
            },
            "od_service": {
                "od_key": "PVG-PEK",
                "trip_type": "OW",
                "route_type": "domestic",
                "passenger_count": 1,
                "service_tags": ["business", "priority"]
            },
            "external_dependencies": {
                "tag_dict": {"business": "商务出行", "priority": "优先服务"},
                "channel_dict": {"direct_web": "官网"},
                "activity_dict": {"SPRING_FAMILY": "春季活动"}
            }
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["bundles"]
    assert payload["view_display"]
    assert any("被纳入打包候选" in trace for trace in payload["trace"])


def test_create_update_and_delete_product(tmp_path: Path) -> None:
    repository = RetailRepository(
        data_file=tmp_path / "products.json",
        seed_file=Path("/workspace/app/data/seed_products.json"),
    )
    original_repository = app.state.repository
    app.state.repository = repository

    try:
        create_response = client.post(
            "/api/products",
            json={
                "product_code": "WIFI-001",
                "name": "机上 WiFi",
                "description": "短航线机上 WiFi 产品",
                "category": "wifi",
                "enabled": True,
                "sale_price": 35,
                "currency": "CNY",
                "supported_channels": ["direct_web", "mobile_app"],
                "applicable_activity_codes": ["WIFI_PROMO"],
                "traveler_profiles": ["general", "business"],
                "tags": ["connectivity"],
                "attributes": {"duration": "full_flight"}
            },
        )
        assert create_response.status_code == 201
        created = create_response.json()

        update_response = client.put(
            f"/api/products/{created['id']}",
            json={
                "product_code": created["product_code"],
                "name": created["name"],
                "description": created["description"],
                "category": created["category"],
                "enabled": False,
                "sale_price": 30,
                "currency": created["currency"],
                "supported_channels": created["supported_channels"],
                "applicable_activity_codes": created["applicable_activity_codes"],
                "traveler_profiles": created["traveler_profiles"],
                "tags": created["tags"],
                "attributes": created["attributes"],
            },
        )
        assert update_response.status_code == 200
        assert update_response.json()["enabled"] is False

        delete_response = client.delete(f"/api/products/{created['id']}")
        assert delete_response.status_code == 204
    finally:
        app.state.repository = original_repository
