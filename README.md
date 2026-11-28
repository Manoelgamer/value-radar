# Value Radar

App **open-source** para avaliar ações da B3 com múltiplos métodos de preço justo, consenso de analistas e diagnóstico de relatórios financeiros.

> **Projeto separado do [Trade Radar](https://github.com/Manoelgamer/trade-radar).** O Trade Radar mostra cotações e carteira; o Value Radar responde **"vale a pena comprar hoje, e por quê?"**.

> **Aviso:** conteúdo estritamente educacional. Não é recomendação personalizada de investimento. Preços-alvo e dados fundamentalistas podem estar defasados.

## O que está planejado

- **Múltiplas fontes**: Brapi (preços, indicadores, proventos), CVM DFP/ITR (demonstrações), Banco Central (IF.data, SELIC/IPCA/Focus) e tabelas de cobertura de analistas publicadas pelas empresas.
- **Ensemble de preço justo**: Graham Number, Graham Growth, DDM/Gordon, DCF com cenários, P/L normalizado, EV/EBITDA de pares, P/VPA e CAPE — com pesos por setor e normalização para empresas cíclicas.
- **Consenso de grandes players**: mediana dos alvos, ponderação por idade, dispersão, quantidade de casas e revisões recentes. Nunca usar a média sozinha.
- **Diagnóstico de relatórios**: leitura de DFP/ITR e earnings release para detectar contradições como "receita cresceu, mas inadimplência e custo de crédito pioraram".
- **Veredito explicável**: score 0–100 com o motivo da recomendação e o que observar no próximo trimestre.

A especificação completa está em [`docs/value-radar.md`](docs/value-radar.md). A auditoria com quatro agentes (fórmulas, casas de análise, índices/macro e leitura de relatórios) está em [`docs/pesquisa-agentes.md`](docs/pesquisa-agentes.md).

O esboço da interface já inclui calculadoras de preço justo (Graham, Gordon, Graham Growth, P/L, P/VPA e consenso), DCF com cenários, consenso de analistas com mediana/dispersão e custo de capital (β, ERP Brasil e WACC).

## Status

Fase de scaffold: backend mínimo em Python (stdlib), com:

- `backend/sources/brapi.py` — cliente dos endpoints fundamentalistas
- `backend/valuation.py` — Graham, Gordon e faixa de valor
- `backend/consensus.py` — normalização e agregação de alvos de analistas
- `backend/server.py` — endpoints `/api/health`, `/api/valuation`, `/api/consensus`

## Como rodar

```bash
python3 backend/server.py
# http://localhost:8766/api/health
```

Testes:

```bash
python3 -m unittest discover -s tests -v
```

## Licença

MIT — veja [LICENSE](LICENSE).
