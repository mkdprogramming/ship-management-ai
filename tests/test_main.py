import os
os.environ["DATABASE_URL"] = "sqlite:///./data/test_ship.db"
# fresh DB for tests
if os.path.exists("data/test_ship.db"):
    os.remove("data/test_ship.db")
from fastapi.testclient import TestClient
from src.main import app
from src.optimizer import optimise_route, fuel_estimate
client = TestClient(app)

def test_health_and_seed():
    assert client.get("/health").json()["status"] == "ok"
    vs = client.get("/vessels").json()["vessels"]
    assert len(vs) >= 3 and vs[0]["name"] == "MV Padma Star"

def test_voyage_and_fuel():
    r = client.post("/voyages", json={"vessel_id": 1, "origin": "Chattogram", "destination": "Singapore", "distance_nm": 1200, "speed_kn": 14, "weather": "calm"})
    assert r.status_code == 201 and r.json()["fuel_estimate_tonnes"] > 0
    assert client.post("/voyages", json={"vessel_id": 99, "origin": "A", "destination": "B", "distance_nm": 10, "speed_kn": 12}).status_code == 404

def test_optimise():
    r = client.post("/optimise-route", json={"distance_nm": 1000, "weather": "rough", "deadline_hours": 80})
    assert r.status_code == 200
    assert r.json()["speed_kn"] <= 20 and r.json()["eta_hours"] <= 80
    assert optimise_route(1000, "calm")["fuel_tonnes"] < optimise_route(1000, "rough")["fuel_tonnes"]
    assert fuel_estimate(100, 10, "calm") < fuel_estimate(100, 20, "calm")

def test_maintenance_alerts():
    alerts = client.get("/maintenance").json()["alerts"]
    assert all(a["due_in_days"] <= 14 for a in alerts) and len(alerts) >= 2
