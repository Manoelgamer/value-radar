# Especificação — Value Radar

## 1. Propósito

O Trade Radar responde "quanto vale hoje?". O Value Radar responde **"vale a pena comprar hoje, e por quê?"**.

Diferenças centrais:
- não entrega um único "preço justo": entrega **faixa + método + premissas + risco**;
- trata **cíclicas** de forma diferente de **perenes**;
- usa **dívida, qualidade do lucro e diagnóstico do relatório** como filtros de segurança;
- agrega **preços-alvo de grandes casas de análise** com mediana, idade e dispersão;
- gera recomendação **explicável**, nunca "compre às cegas".

Aviso permanente: projeto educacional, não recomendação personalizada de investimento.

---

## 2. Fontes de dados

| Fonte | Dados | Papel | Confiança |
|---|---|---|---|
| Brapi | cotação, P/L, P/VP, LPA, VPA, DY, EBITDA, dívida, FCF, proventos, histórico, perfil, insiders | base quantitativa | alta (com timestamp) |
| CVM DFP/ITR | BPA, BPP, DRE, DFC, DVA — 5 anos, licença ODbL, atualização semanal | verdade contábil | máxima |
| BCB IF.data / macro | Basileia, CET1, NPL 90+, provisões; SELIC, IPCA, PTAX, Focus | bancos e custo de capital | máxima |
| RI das empresas | tabela de cobertura de analistas, apresentações, guidance | consenso e narrativa | média |
| bolsai / Partnr | indicadores TTM prontos | complemento/fallback | média |
| Notícias | contexto e revisões | sinal fraco | baixa |

Regras: token no backend; cache com TTL; **nulo nunca é zero**; todo número carrega `source`, `asOfDate` e `url`. Não raspar sites da B3 ou Status Invest (termos vedam coleta automatizada).

---

## 3. Consenso de analistas

Observação mínima:

```json
{
  "house": "BTG Pactual",
  "analyst": "...",
  "recommendation": "Compra",
  "target": 45.0,
  "publishedAt": "2026-11-22",
  "horizonMonths": 12,
  "sourceUrl": "https://ri.../cobertura-de-analistas"
}
```

Normalização:
1. manter apenas a última revisão por casa;
2. recomendação → escala ordinal (Compra=1, Neutro=2, Venda=3);
3. horizontes diferentes convertidos para 12 meses (marcar quando não conversível);
4. peso por idade: `peso = 0,5 ^ (dias / 90)` (meia-vida de 90 dias).

Agregação:
- **mediana** como número principal (alvo extremo não puxa o consenso);
- média ponderada por recência como comparador;
- mínimo, máximo, desvio-padrão e coeficiente de variação (dispersão = debate);
- quantidade de casas e idade da última revisão;
- upgrades/downgrades em 90 dias.

Gate: ≥3 casas **e** CV <30% → "consenso". Caso contrário → "opiniões divergentes".

Viés conhecido: analistas sell-side no Brasil concentram recomendações de compra e têm consistência menor que em mercados internacionais; alvos costumam levar meses para serem atingidos. O consenso é **um input**, não um veredito.

---

## 4. Ensemble de preço justo

| Método | Fórmula | Melhor uso |
|---|---|---|
| Graham Number | √(22,5 × LPA × VPA) | industriais, utilities (LPA mediano de 3 anos) |
| Graham Growth | LPA × (8,5 + 2g) × 4,4 / Y — **g e Y em pontos percentuais** | crescimento moderado |
| DDM / Gordon | D₁ / (r − g), com D₁ = D₀(1+g) | bancos, seguradoras, alto payout |
| DCF 3 cenários | Σ FCF/(1+WACC)^t + valor terminal | industrial, consumo, saúde, tech |
| P/L normalizado | LPA_normal × mediana do setor | maioria das ações |
| EV/EBITDA pares | (EBITDA × múltiplo) − dívida líquida | não-financeiras |
| P/VPA | VPA × múltiplo do setor | bancos, seguros, imobiliário |
| CAPE | preço / lucro médio de 10 anos ajustado pela inflação | cíclicas |

Regras:
- bancos: **sem EBITDA**; priorizar DDM + P/VPA + P/L normalizado;
- cíclicas: normalizar LPA/EBITDA no meio do ciclo antes de qualquer múltiplo;
- perenes: suavizar LPA em 3 anos, exigir FCF positivo e ROE consistente;
- FIIs: P/VPA + FFO/AFFO + yield — nunca Graham/DDM de ação.

Combinação:

```
valor_modelos = Σ(peso_método × fair_value_método)
valor_final   = 60% × valor_modelos + 40% × mediana_consenso
```

Se `|valor_modelos − consenso| / valor_modelos > 25%`, emitir selo **"divergência"** e mostrar os dois números com o motivo provável.

Saída: faixa conservadora/base/otimista e tabela de sensibilidade (WACC ±2 p.p., g ±1 p.p., LPA ±10%).

---

## 5. Diagnóstico de relatórios

Pacotes de indicadores por setor:

- **Bancos**: NPL >90d, NPL inicial, cobertura (provisões/NPL), custo de crédito, PDD, Basileia, CET1, eficiência, NIM/spread, receita de serviços, inadimplência por carteira (PF, empresas, agro), pagamentos em dia, guidance revisado.
- **Seguros**: sinistralidade, combined ratio, prêmios emitidos, reservas.
- **Varejo**: vendas mesmas lojas, margem bruta, giro de estoque, despesas.
- **Utilities**: tarifa, volume, capex, dívida regulatória.
- **Cíclicas**: custo caixa, preço realizado, dívida líquida/EBITDA, normalização de margem.
- **FIIs**: vacância, inadimplência, P/VPA, FFO/AFFO, tipo de crédito.

Regras de contradição (exemplos):

```text
receita ↑ E NPL90 +50bps E cobertura −10pp → "crescimento comprado a risco" (−15)
CET1 −30bps E guidance cortado            → "capital sob pressão" (−10)
lucro ↑ E FCF ↓ E PDD ↑                   → "lucro sem caixa" (−12)
margem ↓ E custos ↑ mais que receita      → "crescimento sem eficiência" (−8)
itens atípicos >20% do lucro              → "qualidade do lucro duvidosa" (−10)
```

Caso real de referência: Banco do Brasil 3T26 — carteira +2,2%, NPL 4,51%→6,08%, cobertura 148%→138%, custo de crédito R$21,2 bi (+18,4% a.a.), lucro −66,5%, ROE 8,4%→2,8%, guidance de R$18–22 bi para R$9–11 bi. Crescimento e deterioração acontecendo juntos.

Narrativa × números: quando a administração cita "reestruturação", "normalização" ou "ação corretiva", mostrar o que foi dito ao lado do que os indicadores mostram. LLM entra apenas para resumir cifras já validadas e citadas — nunca para inventar número.

---

## 6. Veredito

Score 0–100:

| Bloco | Peso |
|---|---:|
| Valuation (desconto do ensemble) | 30 |
| Qualidade (ROE, ROIC, margens, FCF) | 20 |
| Dívida e liquidez | 15 |
| Diagnóstico do relatório | 20 |
| Consenso e revisões | 10 |
| Ciclicalidade/perenidade | 5 |

- **COMPRA**: score ≥75, desconto ≥20% e sem sinal vermelho
- **MONITORAR**: 60–74 ou desconto 10–20%
- **EVITAR**: <60, dívida crítica, prejuízo ou desconto "falso" de ciclo no topo

O texto do veredito deve explicar os três maiores motivos e o que checar no próximo trimestre.

---

## 7. Arquitetura

```
backend/
  sources/
    brapi.py        # cotações, estatísticas, demonstrações, proventos
    cvm.py          # DFP/ITR (CSV/ODbL)
    bacen.py        # IF.data + macro
    analysts.py     # cobertura de RI (curadoria com proveniência)
  valuation.py      # ensemble e normalização
  consensus.py      # alvos de analistas
  signals.py        # regras setoriais
  diagnostics.py    # diagnóstico do trimestre
  server.py         # /api/valuation, /api/consensus, /api/diagnostics, /api/screener
data/
  radar.sqlite      # prices, fundamentals, analyst_targets, valuations, diagnostics, snapshots
```

---

## 8. MVP

1. 30 ações líquidas (PETR4, VALE3, ITUB4, BBAS3, WEGE3, ABEV3, PRIO3, CSNA3, EQTL3, TOTS3…)
2. Brapi `statistics` + `financial-data` + `dividends`
3. Graham (LPA mediano), Gordon, P/L normalizado, P/VPA para bancos
4. Consenso com mediana, idade e dispersão
5. Classificação cíclica/perene e ajuste de dívida
6. Tela de oportunidades + análise com veredito explicável

Depois: DCF com cenários, CAPE, histórico de 5 anos, alertas e integração com carteira.

---

## 9. Referências

- [Brapi — dados financeiros](https://brapi.dev/docs/acoes/dados-financeiros)
- [Brapi — estatísticas](https://brapi.dev/docs/acoes/estatisticas)
- [Brapi — dividendos](https://brapi.dev/docs/acoes/dividendos)
- [CVM — DFP](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp) e [ITR](https://dados.cvm.gov.br/dataset/cia_aberta-doc-itr)
- [Credit Guide — indicadores de bancos](https://creditguide.com.br/ajuda/artigos/indicadores-bancos)
- [BBVA — qualidade de crédito (NPL, cobertura, custo de risco)](https://bbva.com/en/economy-and-finance/how-is-a-banks-credit-quality-measured)
- [Economatica — consenso de analistas](https://www.economatica.com/blog/consenso-de-analistas-o-alvo-quem-publicou-e-o-quanto-eles-discordam)
- [FGV — analistas sell-side no Brasil](https://periodicos.fgv.br/rbfin/article/download/35208/56146)
- [Graham number — Wikipedia](https://en.wikipedia.org/wiki/Graham_number)
- [CAPE — Investopedia](https://www.investopedia.com/terms/c/cape-ratio.asp)
- [EBC — como ler relatório de resultados em 10 minutos](https://www.ebc.com/pt/forex/como-ler-um-relatorio-de-resultados-sendo-iniciante-guia-de-7-passos)
