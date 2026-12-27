# A conta de Maceió

![tests](https://github.com/tavarestn/braskem-maceio-analysis/actions/workflows/ci.yml/badge.svg)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25546990.svg)](https://doi.org/10.5281/zenodo.25546990)
![dados](https://img.shields.io/badge/dados-IBGE%20·%20SEC%20·%20Senado-009c3b)

**Uma análise aberta, com dados públicos, do afundamento do solo em cinco bairros de Maceió ligado à
extração de sal-gema: quem saiu, quanto foi pago, quanto foi multado e o que ainda está em aberto.**

> *English summary: an open-data analysis of the Maceió (Brazil) ground-subsidence disaster. Using the
> 2010 and 2022 censuses, it measures how the five affected neighbourhoods emptied out, and sets the
> fines, settlements, payments and estimates side by side, each with its public source.*

| | |
|---|---|
| **Pergunta** | Quantas pessoas saíram dos bairros atingidos pelo afundamento do solo em Maceió, e quanto já foi pago e multado? |
| **Método** | Microdados dos Censos 2010 e 2022 do IBGE por bairro e por setor censitário, com interpolação areal, e uma base de valores com a fonte de cada linha. |
| **Resultado** | Os cinco bairros foram de 61.497 para 32.296 moradores (-47,5%); 33 setores perderam mais de 80% dos moradores. |
| **Ver** | [Página interativa](https://tavarestn.github.io/braskem-maceio-analysis/) · [artigo](docs/ARTIGO.md) · dados em `data/processed/` · [dicionário de dados](docs/DICIONARIO_DE_DADOS.md) |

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

### Quarteirão por quarteirão

O bairro inteiro não é a área de risco, então a análise desce ao **setor censitário** (a menor unidade
do IBGE). Como os setores mudaram entre 2010 e 2022, a população de 2022 é redistribuída pela malha de
2010 proporcionalmente à área.

![Área esvaziada](docs/figures/07_area_esvaziada.png)

- **33 setores perderam mais de 80% dos moradores.** Tinham **26.952 pessoas e 7.783 domicílios em
  2010**; em 2022, a estimativa é de **394 pessoas**.
- O resultado quase não muda com o limiar: de 25,7 mil (perda acima de 90%) a 30,5 mil pessoas
  (perda acima de 50%). Ver [`sensibilidade_limiar.csv`](data/processed/sensibilidade_limiar.csv).
- Fora dos bairros atingidos, setores com a mesma queda somam só 4,1 mil moradores: o esvaziamento é
  concentrado na área afetada.

![Quem morava](docs/figures/08_quem_morava.png)

- Quem morava na área esvaziada **não era mais rico que a média da cidade**: renda média do responsável
  de R$ 1.304 em 2010, contra R$ 1.325 no resto de Maceió; 59% pretos ou pardos, contra 62%.
- Dentro da área há muita diferença: no Mutange e na parte esvaziada do Bom Parto, a renda média do
  responsável era de cerca de R$ 560 a R$ 590.

### O que dizem os satélites

Um estudo com radar de satélite (Sentinel-1, 2016–2024) encontrou cerca de **54,8 km² de Maceió
afundando pelo menos 3 mm por ano**, dos quais só 8,6 km² ficam na área central de mineração
(Lima et al., *Remote Sensing*, 2025). Os números estão em
[`insar_published.csv`](data/curated/insar_published.csv); este repositório não processa as imagens.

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
| [`data/processed/setores_2010_2022.csv`](data/processed/setores_2010_2022.csv) | Um setor de 2010 por linha: moradores 2010, estimativa 2022, renda, cor ou raça, zona | IBGE, interpolação areal |
| [`data/processed/perfil_2010_por_zona.csv`](data/processed/perfil_2010_por_zona.csv) | Perfil de 2010 por zona | IBGE |
| [`data/processed/setores_bairros_atingidos.geojson`](data/processed/setores_bairros_atingidos.geojson) | Setores dos bairros atingidos com a classificação | IBGE |
| [`data/curated/money.csv`](data/curated/money.csv) | Multas, acordos, pagamentos, pedidos e estimativas | Uma URL por linha |
| [`data/curated/pcf_paid_over_time.csv`](data/curated/pcf_paid_over_time.csv) | Valor acumulado pago aos moradores | Uma URL por linha |
| [`data/curated/cavities.csv`](data/curated/cavities.csv) | Situação das 35 cavidades | Braskem, release 2T26 |
| [`data/curated/timeline.csv`](data/curated/timeline.csv) | Marcos do caso | Uma URL por linha |

## Como reproduzir

```bash
git clone https://github.com/tavarestn/braskem-maceio-analysis.git
cd braskem-maceio-analysis
pip install -r requirements.txt
python scripts/build.py      # baixa ~110 MB do IBGE, recalcula as tabelas e refaz os gráficos
pytest -q
```

## Método e limites

- **População:** 2010 usa os setores censitários (pessoas residentes) somados por bairro; 2022 usa os
  agregados por bairro do IBGE. Os nomes são casados sem acento e sem maiúsculas; os 50 bairros casam.
- **O bairro inteiro não é a área de risco.** Por isso existe a análise por setor. A "área esvaziada" é
  observada pela queda de população, e não o polígono oficial da Defesa Civil, que não está disponível
  em formato aberto. É um limite inferior.
- **Interpolação por área** supõe que as pessoas estão distribuídas de forma uniforme dentro de cada
  setor de 2022.
- **2010 não é 2018.** O Censo 2010 é o retrato mais próximo antes do tremor nesse nível de detalhe.
- **Outros bairros também perderam gente** (Jaraguá -53%, Centro -28%) por razões que este estudo não
  investiga, como o esvaziamento do centro histórico.
- **Valores financeiros** são nominais, sem correção pela inflação, e vêm de fontes diferentes (empresa,
  órgãos públicos, imprensa). Cada linha tem o link; somar categorias diferentes não faz sentido e o
  repositório não faz isso.
- **Nada aqui é julgamento.** A Braskem é ré numa ação penal ainda não julgada; estimativas da PF e
  pedidos das Defensorias são posições de parte. A empresa contesta algumas multas.

## Artigo

O método completo, os resultados e os limites estão em formato acadêmico em
[`docs/ARTIGO.md`](docs/ARTIGO.md), como base para TCC ou iniciação científica.

## Próximos passos

- Vetorizar o Mapa de Linhas de Ações Prioritárias (versão 5) e repetir a análise com a área oficial.
- Cruzar a área esvaziada com as classes de velocidade de afundamento do estudo de satélite.

---
Feito por **Antonio Tavares**: KYC, crimes financeiros, dados e automação com IA.
Dados públicos; correções são bem-vindas via *issue*.

## Como citar

Tavares, A. (2026). *A conta de Maceió: deslocamento populacional causado pela subsidência em Maceió (AL),
Censos 2010 e 2022* (v1.0.0) [Conjunto de dados e código]. Zenodo. https://doi.org/10.5281/zenodo.25546990

O DOI acima sempre aponta para a versão mais recente. A versão 1.0.0 tem o DOI 10.5281/zenodo.25546991.
