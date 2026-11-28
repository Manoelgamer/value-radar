"""Normalização e agregação de preços-alvo de analistas."""
from datetime import date, datetime
from statistics import median, pstdev

RATING_SCALE = {
    "compra": 1, "buy": 1, "outperform": 1, "overweight": 1, "strong buy": 1,
    "neutro": 2, "hold": 2, "neutral": 2, "market perform": 2,
    "venda": 3, "sell": 3, "underperform": 3, "underweight": 3,
}


def _parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value)[:10]).date()
    except ValueError:
        return None


def normalize(items, today=None, half_life=90):
    """Mantém a última revisão por casa e calcula peso por idade."""
    today = today or date.today()
    latest = {}
    for item in items or []:
        house = str(item.get("house") or "?").strip().lower()
        published = _parse_date(item.get("publishedAt"))
        previous = latest.get(house)
        if previous and (previous.get("_date") or date.min) > (published or date.min):
            continue
        target = item.get("target")
        try:
            target = float(target)
        except (TypeError, ValueError):
            continue
        if target <= 0:
            continue
        entry = dict(item)
        entry["house"] = house
        entry["target"] = target
        entry["_date"] = published
        latest[house] = entry
    out = []
    for entry in latest.values():
        age = (today - entry["_date"]).days if entry["_date"] else 180
        age = max(0, age)
        weight = 0.5 ** (age / half_life)
        out.append({**entry, "ageDays": age, "weight": round(weight, 4)})
    return out


def aggregate(items, current_price, today=None):
    """Produz mediana, média, média ponderada, dispersão e rótulo de confiança."""
    norm = normalize(items, today=today)
    if not norm:
        return None
    values = [item["target"] for item in norm]
    weights = [item["weight"] for item in norm]
    med = median(values)
    mean = sum(values) / len(values)
    weighted = sum(v * w for v, w in zip(values, weights)) / sum(weights)
    deviation = pstdev(values) if len(values) > 1 else 0
    cv = deviation / mean if mean else 0
    ratings = {}
    for item in norm:
        key = str(item.get("recommendation") or "").lower()
        ratings[key] = ratings.get(key, 0) + 1
    return {
        "count": len(values),
        "median": round(med, 2),
        "mean": round(mean, 2),
        "weightedMean": round(weighted, 2),
        "min": round(min(values), 2),
        "max": round(max(values), 2),
        "cv": round(cv, 3),
        "latestAgeDays": min(item["ageDays"] for item in norm),
        "ratings": ratings,
        "label": "consenso" if len(values) >= 3 and cv < 0.30 else "opiniões divergentes",
        "upsidePct": round((med / current_price - 1) * 100, 2) if current_price else None,
        "houses": [item["house"] for item in norm],
    }
