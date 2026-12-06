"""Ship Management AI — vessels, voyages, cargo, crew notes, route-fuel optimiser."""
import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from src.db import connect, init_db, rows
from src.optimizer import optimise_route, fuel_estimate

app = FastAPI(title="Ship Management AI", version="1.0.0")
init_db()

class VesselCreate(BaseModel):
    name: str; type: str = "Container"; capacity_teu: int = Field(ge=0)

class VoyageCreate(BaseModel):
    vessel_id: int; origin: str; destination: str
    distance_nm: float = Field(gt=0); speed_kn: float = Field(ge=5, le=30)
    weather: str = "calm"

class OptimiseRequest(BaseModel):
    distance_nm: float = Field(gt=0); weather: str = "calm"; deadline_hours: float | None = None

@app.get("/health")
def health():
    return {"status": "ok", "service": "ship-management-ai"}

@app.get("/vessels")
def vessels():
    with connect() as c: return {"vessels": rows(c, "SELECT * FROM vessels")}

@app.post("/vessels", status_code=201)
def add_vessel(v: VesselCreate):
    with connect() as c:
        cur = c.execute("INSERT INTO vessels (name,type,capacity_teu) VALUES (?,?,?)",
                        (v.name, v.type, v.capacity_teu)); c.commit()
        return {"id": cur.lastrowid, **v.model_dump(), "status": "active"}

@app.get("/voyages")
def voyages():
    with connect() as c: return {"voyages": rows(c, "SELECT * FROM voyages")}

@app.post("/voyages", status_code=201)
def add_voyage(v: VoyageCreate):
    with connect() as c:
        if not c.execute("SELECT 1 FROM vessels WHERE id=?", (v.vessel_id,)).fetchone():
            raise HTTPException(404, "Vessel not found")
        fuel = fuel_estimate(v.distance_nm, v.speed_kn, v.weather)
        cur = c.execute("INSERT INTO voyages (vessel_id,origin,destination,distance_nm,speed_kn,weather) VALUES (?,?,?,?,?,?)",
                        (v.vessel_id, v.origin, v.destination, v.distance_nm, v.speed_kn, v.weather))
        c.commit()
        return {"id": cur.lastrowid, **v.model_dump(), "status": "planned", "fuel_estimate_tonnes": fuel}

@app.post("/optimise-route")
def optimise(req: OptimiseRequest):
    return optimise_route(req.distance_nm, req.weather, req.deadline_hours)

@app.get("/maintenance")
def maintenance():
    with connect() as c:
        return {"alerts": rows(c, "SELECT * FROM maintenance WHERE due_in_days <= 14 ORDER BY due_in_days")}

@app.get("/ui")
def ui():
    return FileResponse(os.path.join(os.path.dirname(__file__), "..", "static", "index.html"))
