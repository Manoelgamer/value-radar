"""Regras determinísticas para interpretar relatórios financeiros.

Os sinais são pensados para serem explicáveis: cada um traz rótulo, detalhe,
severidade e impacto no score. Nenhum número é inventado — a função recebe
métricas já normalizadas pela camada de fontes.
"""

SEVERITY_ORDER = {"info": 0, "warning": 1, "critical": 2}


def _delta(current, previous):
    if current is None or previous is None:
        return None
    try:
        return float(current) - float(previous)
    except (TypeError, ValueError):
        return None


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _signal(label, detail, severity="warning", points=0):
    return {"label": label, "detail": detail, "severity": severity, "points": points}


def bank_signals(current, previous=None):
    """Analisa métricas de banco (valores em % ou booleanos)."""
    cur = current or {}
    prev = previous or {}
    out = []

    revenue = _num(cur.get("revenueGrowth"))
    loan = _num(cur.get("loanGrowth"))
    npl = _num(cur.get("npl90"))
    npl_prev = _num(prev.get("npl90"), npl)
    dnpl = _delta(npl, npl_prev)

    coverage = _num(cur.get("coverage"))
    cov_prev = _num(prev.get("coverage"), coverage)
    dcov = _delta(coverage, cov_prev)

    initial_npl = _num(cur.get("nplInitial"))
    initial_prev = _num(prev.get("nplInitial"), initial_npl)
    dinitial = _delta(initial_npl, initial_prev)

    cet1 = _num(cur.get("cet1"))
    cet1_prev = _num(prev.get("cet1"), cet1)
    dcet1 = _delta(cet1, cet1_prev)

    cost_credit = _num(cur.get("costOfCredit"))
    nim_reported = _num(cur.get("nimReported"))
    nim_risk = _num(cur.get("nimRiskAdjusted"))
    one_off = _num(cur.get("oneOffShare"))
    pretax = _num(cur.get("pretaxProfit"))
    net_profit = _num(cur.get("netProfit"))
    guidance_cut = bool(cur.get("guidanceCut"))
    restructuring = bool(cur.get("restructuring"))

    if dnpl is not None and dnpl > 0.5:
        out.append(_signal(
            "Inadimplência piorando",
            "NPL >90d subiu %.2f p.p. no trimestre (%.2f%% → %.2f%%)." % (dnpl, npl_prev, npl),
            "critical", -15,
        ))

    if dinitial is not None and dinitial > 0 and (dnpl is None or dnpl <= 0.2):
        out.append(_signal(
            "NPL inicial antecede piora",
            "Inadimplência 15–90d subiu %.2f p.p. antes do 90+ — sinal antecedente." % dinitial,
            "warning", -8,
        ))

    if dnpl is not None and dnpl > 0 and dcov is not None and dcov < 0:
        out.append(_signal(
            "Colchão de provisões encolhendo",
            "Cobertura caiu %.2f p.p. (%.2f%% → %.2f%%) enquanto o NPL subia." % (dcov, cov_prev, coverage),
            "critical", -12,
        ))

    if (revenue > 0 or loan > 0) and dnpl is not None and dnpl > 0.5:
        out.append(_signal(
            "Crescimento comprado a risco de crédito",
            "Receita/carteira cresceram, mas a qualidade da carteira piorou.",
            "critical", -15,
        ))

    if nim_risk > 0 and nim_reported > 0 and nim_risk < nim_reported:
        out.append(_signal(
            "NIM pós-risco abaixo do reportado",
            "Margem reportada %.2f%%, mas ajustada ao risco %.2f%%." % (nim_reported, nim_risk),
            "warning", -8,
        ))

    if cost_credit > 0 and nim_reported > 0 and cost_credit > nim_reported * 0.6:
        out.append(_signal(
            "Custo de crédito consome a margem",
            "Custo de crédito %.2f%% vs. NIM reportado %.2f%%." % (cost_credit, nim_reported),
            "critical", -12,
        ))

    if dcet1 is not None and dcet1 < -0.3:
        out.append(_signal(
            "Capital regulatório sob pressão",
            "CET1 recuou %.2f p.p. (%.2f%% → %.2f%%)." % (dcet1, cet1_prev, cet1),
            "warning", -10,
        ))

    if guidance_cut:
        out.append(_signal(
            "Guidance revisado para baixo",
            "A administração reduziu a projeção de lucro/carteira.",
            "warning", -10,
        ))

    if one_off > 20:
        out.append(_signal(
            "Qualidade do lucro duvidosa",
            "Itens atípicos representam %.1f%% do lucro." % one_off,
            "warning", -10,
        ))

    if pretax < 0 < net_profit:
        out.append(_signal(
            "Lucro dependente de imposto/ganho não operacional",
            "Resultado antes de imposto negativo, mas lucro líquido positivo.",
            "critical", -15,
        ))

    if restructuring:
        out.append(_signal(
            "Reestruturação em andamento",
            "A companhia declarou reestruturação — exigir explicação coerente dos números.",
            "info", 0,
        ))

    if dnpl is not None and dnpl < -0.2 and dcov is not None and dcov > 0:
        out.append(_signal(
            "Qualidade da carteira melhorou",
            "NPL caiu e cobertura subiu no trimestre.",
            "info", 8,
        ))

    if dcet1 is not None and dcet1 > 0.2:
        out.append(_signal(
            "Capital regulatório fortalecido",
            "CET1 subiu %.2f p.p. no trimestre." % dcet1,
            "info", 5,
        ))

    has_critical = any(s["severity"] == "critical" for s in out)
    if revenue > 0 and not has_critical:
        out.append(_signal(
            "Crescimento sem sinais críticos",
            "Receita cresceu sem deterioração relevante nos indicadores de risco.",
            "info", 5,
        ))

    return out


def company_signals(current, previous=None):
    """Regras gerais para empresas não-financeiras."""
    cur = current or {}
    prev = previous or {}
    out = []

    fcf = cur.get("fcf")
    profit = cur.get("netProfit")
    revenue = _num(cur.get("revenueGrowth"))
    margin_cur = _num(cur.get("operatingMargin"))
    margin_prev = _num(prev.get("operatingMargin"), margin_cur)
    dm = _delta(margin_cur, margin_prev)
    one_off = _num(cur.get("oneOffShare"))
    inventory = _num(cur.get("inventoryGrowth"))
    guidance_cut = bool(cur.get("guidanceCut"))

    if fcf is not None and _num(profit) > 0 and _num(fcf) < 0:
        out.append(_signal(
            "Lucro sem geração de caixa",
            "Lucro líquido positivo, mas fluxo de caixa livre negativo.",
            "critical", -12,
        ))

    if revenue > 0 and dm is not None and dm < -1:
        out.append(_signal(
            "Crescimento sem eficiência",
            "Receita cresceu, mas margem operacional caiu %.2f p.p." % dm,
            "warning", -8,
        ))

    if one_off > 20:
        out.append(_signal(
            "Ajustes 'não recorrentes' repetidos",
            "Itens atípicos representam %.1f%% do lucro." % one_off,
            "warning", -10,
        ))

    if inventory > revenue and revenue > 0:
        out.append(_signal(
            "Estoques crescem mais que vendas",
            "Possível markdown adiado ou envelhecimento de estoque.",
            "warning", -8,
        ))

    if guidance_cut:
        out.append(_signal(
            "Guidance revisado para baixo",
            "A administração reduziu projeções.",
            "warning", -10,
        ))

    return out


def analyze(company_type, current, previous=None):
    """Retorna sinais ordenados por severidade."""
    if company_type == "banco":
        signals = bank_signals(current, previous)
    else:
        signals = company_signals(current, previous)
    return sorted(signals, key=lambda s: -SEVERITY_ORDER.get(s["severity"], 0))
