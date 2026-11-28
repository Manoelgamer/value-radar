"""Cliente dos endpoints fundamentalistas da Brapi."""
import json
import urllib.parse
import urllib.request

API = "https://brapi.dev/api/v2"
TIMEOUT = 20


def _get(path, token=None):
    req = urllib.request.Request(
        API + path,
        headers={"Accept": "application/json", "User-Agent": "value-radar/0.1"},
    )
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        return json.load(response)


def _join(symbols):
    return urllib.parse.quote(",".join(symbols))


def statistics(symbols, token=None):
    """P/L, P/VP, LPA, VPA, DY, EV/EBITDA, market cap."""
    return _get("/stocks/statistics?symbols=" + _join(symbols), token)


def financial_data(symbols, token=None, period="annual", mode="current"):
    """Receita, EBITDA, margens, dívida, ROE, FCF."""
    path = "/stocks/financial-data?symbols=%s&period=%s&mode=%s" % (
        _join(symbols), period, mode)
    return _get(path, token)


def dividends(symbols, token=None):
    """Dividendos, JCP, datas-com e pagamento."""
    return _get("/stocks/dividends?symbols=" + _join(symbols), token)


def profile(symbols, token=None):
    """Razão social, CNPJ, setor e descrição."""
    return _get("/stocks/profile?symbols=" + _join(symbols), token)
