"""
Smart Simulation Mode. Additive only; no external APIs.
Simulates weather variability, traffic spikes, crowd variation with realistic fluctuation.
Output marked as "Simulation Mode". Core planner logic unchanged.
"""
from __future__ import annotations
from datetime import date


SIMULATION_MODE_LABEL = "Simulation Mode"


def _seed_from_date(d: date) -> int:
    """Deterministic seed from date for reproducible fluctuation."""
    return d.toordinal() * 31 + d.month + d.day


def _fluct(seed: int, offset: int, scale: float) -> float:
    """Pseudo-random fluctuation in [-scale, +scale] from seed."""
    x = (seed + offset) * 1103515245 + 12345
    x = (x // 65536) % 32768
    return (x / 32768.0 - 0.5) * 2.0 * scale


def simulate_weather_variability(
    daily_forecasts: list[dict] | None,
    start_date: date,
) -> list[dict]:
    """
    Simulate realistic weather variability (temp ±2°C, precip ±1mm).
    Returns list of per-day simulated values; no external API.
    """
    if not daily_forecasts:
        return []
    out = []
    for i, f in enumerate(daily_forecasts):
        if not isinstance(f, dict):
            out.append({"day_index": i, "simulated": False})
            continue
        seed = _seed_from_date(start_date) + i * 7
        t_max = f.get("temperature_2m_max")
        t_min = f.get("temperature_2m_min")
        precip = f.get("precipitation_sum")
        entry = {"day_index": i, "date": f.get("date"), "original": {}, "simulated": {}}
        if t_max is not None:
            v = float(t_max) + _fluct(seed, 0, 2.0)
            entry["original"]["temperature_2m_max"] = t_max
            entry["simulated"]["temperature_2m_max"] = round(v, 1)
        if t_min is not None:
            v = float(t_min) + _fluct(seed, 1, 2.0)
            entry["original"]["temperature_2m_min"] = t_min
            entry["simulated"]["temperature_2m_min"] = round(v, 1)
        if precip is not None:
            v = float(precip) + _fluct(seed, 2, 1.0)
            entry["original"]["precipitation_sum"] = precip
            entry["simulated"]["precipitation_sum"] = round(max(0.0, v), 1)
        out.append(entry)
    return out


def simulate_traffic_spikes(
    activity_hours: list[int],
    start_date: date,
) -> list[dict]:
    """
    Simulate traffic spikes: some hours get a multiplier (realistic fluctuation).
    No external API.
    """
    if not activity_hours:
        return []
    seed = _seed_from_date(start_date)
    out = []
    for idx, hour in enumerate(activity_hours):
        f = _fluct(seed, idx * 11, 1.0)
        multiplier = 1.0
        if 8 <= hour <= 10 or 17 <= hour <= 19:
            multiplier = 1.2 + f * 0.15
        else:
            multiplier = 1.0 + f * 0.1
        multiplier = round(max(0.8, min(1.5, multiplier)), 2)
        out.append({
            "slot_index": idx,
            "hour": hour,
            "travel_time_multiplier": multiplier,
            "spike": multiplier > 1.15,
        })
    return out


def simulate_crowd_variation(
    base_crowd: dict | None,
    start_date: date,
    num_days: int = 1,
) -> list[dict]:
    """
    Simulate crowd variation around base (e.g. hourly_curve).
    Realistic fluctuation; no external API.
    """
    out = []
    curve = (base_crowd or {}).get("hourly_curve") or [50.0] * 24
    seed = _seed_from_date(start_date)
    for day_idx in range(num_days):
        s = seed + day_idx * 17
        simulated_curve = []
        for h in range(24):
            base = curve[h] if h < len(curve) else 50.0
            fl = _fluct(s, h, 12.0)
            val = max(0.0, min(100.0, base + fl))
            simulated_curve.append(round(val, 1))
        out.append({
            "day_index": day_idx,
            "original_curve": curve[:24] if day_idx == 0 else [],
            "simulated_curve": simulated_curve,
            "peak_hour": max(range(24), key=lambda i: simulated_curve[i]),
        })
    return out


def run_smart_simulation(
    start_date: date,
    days_with_weather: list[dict] | None = None,
    activity_start_hours: list[int] | None = None,
    crowd_data: dict | None = None,
    num_days: int = 1,
) -> dict:
    """
    Run Smart Simulation: weather variability, traffic spikes, crowd variation.
    Output is clearly marked as Simulation Mode. No external APIs; no planner changes.
    """
    weather_var = simulate_weather_variability(
        [d.get("weather_forecast") for d in (days_with_weather or []) if isinstance(d, dict)],
        start_date,
    )
    traffic_spikes = simulate_traffic_spikes(
        activity_start_hours or [],
        start_date,
    )
    crowd_var = simulate_crowd_variation(
        crowd_data,
        start_date,
        num_days=max(1, num_days),
    )
    return {
        "mode": SIMULATION_MODE_LABEL,
        "description": "Simulated weather variability, traffic spikes, and crowd variation. Not live data.",
        "weather_variability": weather_var,
        "traffic_spikes": traffic_spikes,
        "crowd_variation": crowd_var,
    }
