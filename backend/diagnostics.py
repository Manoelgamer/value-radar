"""Monta um diagnóstico legível a partir dos sinais do relatório."""
from signals import analyze


def _watchlist(signals):
    labels = " ".join(s["label"].lower() for s in signals)
    items = []
    if "inadimpl" in labels:
        items.append("NPL >90d e NPL inicial no próximo trimestre")
    if "cobertura" in labels or "provis" in labels:
        items.append("índice de cobertura e provisões formadas")
    if "capital" in labels:
        items.append("CET1/Basileia e necessidade de capital")
    if "caixa" in labels:
        items.append("geração de caixa (FCF) no próximo relatório")
    if "margem" in labels:
        items.append("margem operacional e eficiência")
    if "guidance" in labels:
        items.append("nova revisão de guidance e premissas")
    if "lucro" in labels:
        items.append("composição do lucro (itens não recorrentes)")
    return items or ["manter o acompanhamento dos indicadores do setor"]


def diagnose(company_type, current, previous=None):
    """Retorna score 0-100, verdict e resumo em três blocos."""
    signals = analyze(company_type, current, previous)
    score = 50 + sum(s["points"] for s in signals)
    score = max(0, min(100, score))
    verdict = "bom" if score >= 65 else ("atenção" if score >= 45 else "ruim")

    improved = [s["label"] for s in signals if s["points"] > 0]
    worsened = [s["label"] for s in signals if s["points"] < 0]
    notes = [s["label"] for s in signals if s["points"] == 0]

    summary = {
        "melhorou": improved or ["nenhum sinal claro de melhora no período"],
        "piorou": worsened or ["nenhum sinal crítico detectado"],
        "observar": notes + _watchlist(signals),
    }
    return {
        "companyType": company_type,
        "score": score,
        "verdict": verdict,
        "signals": signals,
        "summary": summary,
    }
