# A conta de Maceió

![tests](https://github.com/tavarestn/braskem-maceio-analysis/actions/workflows/ci.yml/badge.svg)
![dados](https://img.shields.io/badge/dados-IBGE%20·%20SEC%20·%20Senado-009c3b)

**Uma análise aberta, com dados públicos, do afundamento do solo em cinco bairros de Maceió ligado à
extração de sal-gema: quem saiu, quanto foi pago, quanto foi multado e o que ainda está em aberto.**

> *English summary: an open-data analysis of the Maceió (Brazil) ground-subsidence disaster. Using the
> 2010 and 2022 censuses, it measures how the five affected neighbourhoods emptied out, and sets the
> fines, settlements, payments and estimates side by side, each with its public source.*

## Por que este repositório existe

O caso de Maceió tem muitos números espalhados em notícias, relatórios do Senado, balanços da empresa e
dados do IBGE. Aqui eles estão **num lugar só, com a fonte de cada linha**, e a parte populacional é
calculada do zero a partir dos microdados do Censo, para que qualquer pessoa possa refazer.

## O que os dados mostram

![População](docs/figures/01_queda_populacao.png)

- **Mutange chegou a zero morador no Censo 2022.** Eram 2.632 em 2010.
- Bebedouro perdeu 89% da população, Pinheiro 72% e Bom Parto 38%.
- Somados, os cinco bairros atingidos foram de **61.497 para 32.296 moradores (-47,5%)**, enquanto o resto
  da cidade cresceu 6,6%. Se tivessem crescido como o resto de Maceió, teriam cerca de 65,6 mil: faltam
  **33,3 mil pessoas**.
- Os domicílios não ocupados (vagos ou de uso ocasional) são 22,8% nos bairros atingidos, contra 16,4% no resto da cidade.

![Mapa](docs/figures/02_mapa_variacao.png)

![A conta](docs/figures/03_a_conta.png)

- As 11 multas da Agência Nacional de Mineração somaram **R$ 40 mil**, segundo o diretor da agência na
  CPI do Senado. A Polícia Federal estima **R$ 40 bilhões** de prejuízo à União. A diferença é de
  1 milhão de vezes.
- Os acordos com a Prefeitura (R$ 1,7 bi) e com o Estado (R$ 1,2 bi, dos quais R$ 139 mi pagos até
  junho de 2026) e as indenizações aos moradores (mais de R$ 4,2 bi) estão na faixa dos bilhões.
- Pedidos ainda não julgados, como o da Defensoria Pública da União (R$ 5 bi), aparecem em cinza.

![Indenizações](docs/figures/04_indenizacoes.png)

![Minas](docs/figures/05_minas.png)

Das 35 minas, 18 eram prioridade de preenchimento. Em junho de 2026, 8 estavam preenchidas com areia,
6 tinham atingido o limite técnico e 11 seguem pressurizadas, com preenchimento previsto ao longo de
anos ou décadas.

![Linha do tempo](docs/figures/06_linha_do_tempo.png)

## Dados

| Arquivo | O que é | Fonte |
|---|---|---|
| [`data/processed/bairros_2010_2022.csv`](data/processed/bairros_2010_2022.csv) | População 2010 e 2022, domicílios e vazios, por bairro | IBGE, calculado por `scripts/build.py` |
| [`data/processed/bairros_maceio.geojson`](data/processed/bairros_maceio.geojson) | Malha dos bairros com a variação | IBGE, malha de bairros 2022 |
| [`data/curated/money.csv`](data/curated/money.csv) | Multas, acordos, pagamentos, pedidos e estimativas | Uma URL por linha |
| [`data/curated/pcf_paid_over_time.csv`](data/curated/pcf_paid_over_time.csv) | Valor acumulado pago aos moradores | Uma URL por linha |
| [`data/curated/cavities.csv`](data/curated/cavities.csv) | Situação das 35 cavidades | Braskem, release 2T26 |
| [`data/curated/timeline.csv`](data/curated/timeline.csv) | Marcos do caso | Uma URL por linha |

## Como reproduzir

```bash
git clone https://github.com/tavarestn/braskem-maceio-analysis.git
cd braskem-maceio-analysis
pip install -r requirements.txt
python scripts/build.py      # baixa ~80 MB do IBGE, recalcula as tabelas e refaz os gráficos
pytest -q
```

## Método e limites

- **População:** 2010 usa os setores censitários (pessoas residentes) somados por bairro; 2022 usa os
  agregados por bairro do IBGE. Os nomes são casados sem acento e sem maiúsculas; os 50 bairros casam.
- **O bairro inteiro não é a área de risco.** A desocupação seguiu o mapa da Defesa Civil, que cobre
  só parte do Farol e de outros bairros. Por isso o Farol cresceu 6% e a queda total subestima quem saiu
  da área de risco em si.
- **Outros bairros também perderam gente** (Jaraguá -53%, Centro -28%) por razões que este estudo não
  investiga, como o esvaziamento do centro histórico.
- **Valores financeiros** são nominais, sem correção pela inflação, e vêm de fontes diferentes (empresa,
  órgãos públicos, imprensa). Cada linha tem o link; somar categorias diferentes não faz sentido e o
  repositório não faz isso.
- **Nada aqui é julgamento.** A Braskem é ré numa ação penal ainda não julgada; estimativas da PF e
  pedidos das Defensorias são posições de parte. A empresa contesta algumas multas.

## Próximos passos

- Cruzar a área do Mapa de Linhas de Ações Prioritárias (versão 5) com os setores censitários.
- Usar o mapa de deformação por satélite já publicado (Sentinel-1, 2016–2024) para comparar
  afundamento e população.
- Estudo de evento com a ação BRKM5 nos marcos do caso.

---
Feito por **Antonio Tavares**: KYC, crimes financeiros, dados e automação com IA.
Dados públicos; correções são bem-vindas via *issue*.
