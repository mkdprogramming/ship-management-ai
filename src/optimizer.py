"""Local-heuristic route & fuel optimiser (no API key needed).

Fuel (tonnes) ~= distance_nm * weather_factor * speed_factor / 100.
weather_factor: calm 1.0, moderate 1.15, rough 1.35.
Slower speeds save fuel; the optimiser suggests the most fuel-efficient
speed in 10–20 kn that still meets the deadline.
"""

def fuel_estimate(distance_nm, speed_kn, weather="calm"):
    wf = {"calm": 1.0, "moderate": 1.15, "rough": 1.35}.get(weather, 1.0)
    sf = 0.8 + (speed_kn / 20.0) * 0.6  # faster = disproportionately more fuel
    return round(distance_nm * wf * sf / 100.0, 2)

def optimise_route(distance_nm, weather="calm", deadline_hours=None):
    best = None
    for speed in range(10, 21):
        hours = distance_nm / speed
        if deadline_hours and hours > deadline_hours:
            continue
        fuel = fuel_estimate(distance_nm, speed, weather)
        if best is None or fuel < best["fuel_tonnes"]:
            best = {"speed_kn": speed, "eta_hours": round(hours, 1), "fuel_tonnes": fuel}
    if best is None:
        best = {"speed_kn": 20, "eta_hours": round(distance_nm / 20, 1),
                "fuel_tonnes": fuel_estimate(distance_nm, 20, weather),
                "note": "Deadline cannot be met below 20 kn."}
    best["weather"] = weather
    best["distance_nm"] = distance_nm
    best["engine"] = "local-heuristic"
    return best
