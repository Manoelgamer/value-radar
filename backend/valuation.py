"""Métodos de preço justo e combinação em faixa de valores."""
import math

# Pesos sugeridos por método. Ajustar por setor na camada de ensemble.
DEFAULT_WEIGHTS = {
    "graham": 0.15,
    "graham_growth": 0.10,
    "ddm": 0.25,
    "dcf": 0.25,
    "pl_normalizado": 0.10,
    "ev_ebitda": 0.10,
    "pvpa": 0.20,
    "cape": 0.10,
}


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def graham_number(lpa, vpa):
    """√(22,5 × LPA × VPA). Requer LPA e VPA positivos."""
    lpa, vpa = _number(lpa), _number(vpa)
    if lpa is None or vpa is None or lpa <= 0 or vpa <= 0:
        return None
    return round(math.sqrt(22.5 * lpa * vpa), 2)


def gordon(dividend, required_return, growth):
    """D1 / (r - g). Retorna None se o denominador for inválido."""
    dividend = _number(dividend)
    required_return = _number(required_return)
    growth = _number(growth)
    if dividend is None or required_return is None or growth is None:
        return None
    if dividend <= 0 or required_return <= growth:
        return None
    return round(dividend / (required_return - growth), 2)


def fair_band(values):
    """Combina métodos ponderados numa faixa conservadora/base/otimista.

    `values` é uma lista de dicionários: {"method": str, "value": number, "weight": number}
    """
    valid = []
    for item in values or []:
        value = _number(item.get("value"))
        weight = _number(item.get("weight")) or DEFAULT_WEIGHTS.get(item.get("method"), 0)
        if value and value > 0 and weight and weight > 0:
            valid.append((item.get("method", "?"), value, weight))
    if not valid:
        return None
    total_weight = sum(weight for _, _, weight in valid)
    base = sum(value * weight for _, value, weight in valid) / total_weight
    return {
        "base": round(base, 2),
        "low": round(base * 0.85, 2),
        "high": round(base * 1.15, 2),
        "methods": [
            {"method": name, "value": round(value, 2), "weight": weight}
            for name, value, weight in valid
        ],
    }
