# Auditoria com múltiplos agentes — resumo das pesquisas

Quatro agentes independentes pesquisaram a web sobre fórmulas, analistas, índices/macro e leitura de relatórios. Este documento consolida os achados que devem orientar o produto.

---

## 1. Fórmulas de preço justo

| Método | Fórmula | Use | Evite |
|---|---|---|---|
| Graham Number | √(22,5 × LPA × VPA) | empresas maduras e asset-heavy | growth, intangíveis, LPA/VPA negativo, cíclicas no pico |
| Graham Growth | LPA × (8,5 + 2g) × 4,4 / Y | sanity check de crescimento vs. juros | g instável, decisão final; **g e Y em pontos percentuais** (ex.: g=10, Y=4,4) |
| DDM / Gordon | D₁ / (r − g), com D₁ = D₀(1+g) | bancos, utilities, alto payout | r próximo de g, sem dividendo, crescimento em estágios |
| DCF (FCFF) | Σ FCFF/(1+WACC)^t + TV; TV = FCFFₙ₊₁/(WACC−g) | fluxo previsível, capex intensivo | FCF negativo sem tese, cíclica sem normalização |
| P/L normalizado | LPA_norm × múltiplo justificado | comparables estáveis | prejuízo, one-offs, ciclo não normalizado |
| EV/EBITDA | (EBITDA × múltiplo) − dívida líquida | capital-intensivas, LPA negativo | bancos e seguradoras (dívida é matéria-prima) |
| P/VPA | (ROE − g)/(r − g) justifica o múltiplo | bancos, seguros, imobiliárias | asset-light, PL negativo, goodwill inflado |
| CAPE | preço real / média 10 anos de LPA real | índices e horizontes 10–20 anos | timing curto, ação individual |

**Normalização de cíclicas:** usar mediana de LPA de 3–5 anos (commodities até 10), ou média de margens aplicada à receita atual, ou LPA_norm = ROE_médio × VPA_atual. Rodar DCF em três cenários (pico/meio/fundo). P/L baixo no pico é armadilha, não oportunidade.

Fontes: [Graham number](https://en.wikipedia.org/wiki/Graham_number) · [CFA — DDM](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation) · [CFA — DCF](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation) · [CFA — múltiplos](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-based-valuation-price-enterprise-value-multiples) · [Dados Shiller/Yale](http://www.econ.yale.edu/~shiller/data.htm) · [Damodaran — commodities](https://pages.stern.nyu.edu/~adamodar/pdfiles/papers/commodity.pdf)

---

## 2. Grandes players e consenso

- Casas: BTG Pactual, XP, Itaú BBA, Bradesco BBI, Morgan Stanley, BofA, Safra, JPMorgan, Citi, Goldman, Santander, UBS BB, BB Investimentos.
- Linguagem: Compra = Outperform = Overweight; Neutro = Market Perform = Equal-weight; Venda = Underperform.
- **Mediana** é o número principal; média e amplitude como contexto. Idade da revisão (meia-vida ~90 dias), nº de casas (filtro comum ≥5), dispersão (CV) e upgrades/downgrades em 90 dias.
- Viés: estudo da FGV (195 ações, 75 corretoras, 569 analistas) encontrou otimismo e concentração em compra; conflito de interesse com investment banking e herding.
- Exemplo Petrobras (RI, 12/11/2026): PETR4 — 12 casas, média R$60,08, máx. R$72, mín. R$49; PETR3 — 10 casas, média R$61,01.
- Brapi expõe `targetMeanPrice`/`targetMedianPrice`, mas a disponibilidade varia por plano — **não depender apenas dela**; usar páginas de RI como fonte com proveniência.

Fontes: [RI Petrobras](https://www.investidorpetrobras.com.br/servicos-ao-investidor/cobertura-de-analistas) · [Economatica](https://www.economatica.com/blog/consenso-de-analistas-o-alvo-quem-publicou-e-o-quanto-eles-discordam) · [FGV](https://periodicos.fgv.br/rbfin/article/view/35208) · [Yale SOM — dispersão](https://insights.som.yale.edu/insights/the-key-information-hiding-behind-consensus-target-stock-prices)

---

## 3. Índices e macro

- **SELIC** é âncora nominal de curto prazo; para DCF longo, melhor Tesouro Prefixado ou IPCA+ (NTN-B).
- **CDI** é o r_d de fato em R$ (`r_d = CDI + spread`); **IPCA** faz a ponte nominal↔real: `(1+r_nom) = (1+r_real)(1+π) − 1`.
- **r_e** = rf_nom + β × ERP_BR. ERP Brasil ≈ **7,47%** (Damodaran, jan/2026); se o beta vier de EUA, usar ERP maduro + λ × CRP — nunca duplicar risco-país com beta do Ibovespa.
- **WACC** = (1−w_d)·r_e + w_d·r_d·(1−t). **PTAX** para converter fluxos em US$; **Ibovespa** e **IFIX** como benchmarks de retorno total.
- Snapshot nov/2026: Selic 13,75%, CDI 13,65%, IPCA 4,63%, PTAX ~5,89, Tesouro IPCA+ 2032 ~7,7% real.

Fontes: [BCB Selic SGS 432](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom) · [BCB Focus](https://www.bcb.gov.br/publicacoes/focus) · [B3 CDI](https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-de-segmentos-e-setoriais/di/metodologia-de-apuracao-da-taxa) · [B3 Ibovespa](https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-amplos/ibovespa.htm) · [Damodaran Brasil](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html)

---

## 4. Leitura de relatórios — sinais de alerta

1. NPL >90d sobe por 2+ trimestres com carteira estagnada.
2. NPL 15–90d e formação de NPL sobem **antes** do 90+.
3. Cobertura cai enquanto NPL sobe; provisão nova menor que a inadimplência nova.
4. Custo de crédito/PDD come o NIM; NIM pós-risco piora embora o reportado melhore.
5. Baixas, renegociações e "pontualização" maquiam a carteira.
6. Crescimento concentrado em segmentos de maior risco.
7. CET1/Basileia recuam com RWA crescendo; payout cortado.
8. Eficiência melhora por adiamento de despesa; "ajuste único" reaparece todo trimestre.
9. Lucro positivo só por crédito fiscal/ganho não operacional; pré-imposto negativo.
10. Lucro sobe mas FCF é negativo; estoque/recebíveis crescem mais que vendas; guidance revisado para baixo.

**Casos reais 3T26:** Nubank — receita +37% e lucro +31%, mas NPL 90+ 6,9%→7,3% e cobertura 244%→234%, NIM pós-risco 12,4%→12,1%. Inter — receita +26%, mas NPL >90d 4,4%→5,3% e cobertura 146%→135%. BB — lucro de R$1,27 bi veio de crédito fiscal de R$3,1 bi; resultado antes de imposto foi −R$832 mi; custo de crédito R$21,2 bi comeu ~81% da margem financeira.

Fontes: [IF.data BCB](https://www3.bcb.gov.br/ifdata/) · [BCB inadimplência](https://dadosabertos.bcb.gov.br/dataset/21082-inadimplencia-da-carteira-de-credito---total) · [RCVM 156](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/100/resol156.pdf) · [Release Nu](https://nu.com/en/newsroom/company/nu-holdings-ltd-reports-third-quarter-2026-financial-results) · [Agência Brasil — BB](https://agenciabrasil.ebc.com.br/economia/noticia/2026-11/lucro-do-bb-cai-665-no-3o-trimestre-com-inadimplencia-do-agro)
