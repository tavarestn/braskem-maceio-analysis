# Dicionário de dados

O que cada arquivo e cada coluna significa. Os arquivos em `data/processed/` são gerados por
`scripts/build.py` a partir dos microdados do IBGE. Os de `data/curated/` foram montados à mão, e cada
linha traz a fonte pública de onde veio. Um teste automático (`tests/test_dictionary.py`) falha se
alguma coluna de algum CSV não estiver descrita aqui.

*English: a column-by-column data dictionary. A test fails if any CSV column is missing from it.*

## Termos usados

- **Bairros atingidos:** Pinheiro, Mutange, Bebedouro, Bom Parto e Farol.
- **Setor censitário:** a menor área do Censo do IBGE. Os setores mudaram entre 2010 e 2022.
- **Interpolação areal:** a população de 2022 é distribuída pelos setores de 2010 na proporção da área
  que cada um cobre. Supõe que as pessoas estão espalhadas por igual dentro do setor.
- **Setor esvaziado:** setor de 2010 com pelo menos 50 moradores que perdeu mais de 80% deles até 2022
  (população estimada em 2022 abaixo de 20% da de 2010).

## data/processed/bairros_2010_2022.csv

Uma linha por bairro de Maceió.

| Coluna | Descrição |
|---|---|
| `bairro` | Nome do bairro. |
| `affected` | `True` para os cinco bairros atingidos. |
| `pop_2010` | Moradores no Censo 2010. |
| `pop_2022` | Moradores no Censo 2022. |
| `change` | `pop_2022` menos `pop_2010`. |
| `change_pct` | Variação percentual entre 2010 e 2022. |
| `dwellings_2022` | Domicílios particulares recenseados em 2022. |
| `occupied_2022` | Domicílios particulares ocupados em 2022. |
| `vacant_share_pct` | Percentual de domicílios não ocupados em 2022. |
| `area_km2` | Área do bairro em km². |

## data/processed/setores_2010_2022.csv

Uma linha por setor censitário de 2010.

| Coluna | Descrição |
|---|---|
| `CD_GEOCODI` | Código do setor censitário de 2010 no IBGE. |
| `NM_BAIRRO` | Bairro do setor. |
| `zone` | `Área esvaziada`, `Bairros atingidos, fora da área esvaziada` ou `Resto da cidade`. |
| `emptied` | `True` se o setor foi esvaziado (ver termos). |
| `pop_2010` | Moradores em 2010. |
| `pop_2022_est` | Moradores em 2022, estimados por interpolação areal. |
| `households_2010` | Domicílios particulares permanentes em 2010. |
| `income_head_2010` | Renda nominal média mensal do responsável pelo domicílio, em reais de 2010. |
| `white` | Moradores que se declararam brancos em 2010. |
| `black` | Moradores que se declararam pretos em 2010. |
| `brown` | Moradores que se declararam pardos em 2010. |
| `race_total` | Total de moradores com cor ou raça declarada em 2010. |

## data/processed/perfil_2010_por_zona.csv

Perfil dos moradores de 2010 em cada zona. A primeira coluna, sem nome no arquivo, é a zona.

| Coluna | Descrição |
|---|---|
| *(primeira coluna)* | Zona, com os mesmos valores de `zone` acima. |
| `sectors` | Número de setores censitários na zona. |
| `pop_2010` | Moradores em 2010. |
| `pop_2022_est` | Moradores estimados em 2022. |
| `households_2010` | Domicílios em 2010. |
| `income_head_2010` | Renda média do responsável pelo domicílio, ponderada pelos domicílios, em reais de 2010. |
| `black_or_brown_pct` | Percentual de moradores pretos ou pardos em 2010. |
| `white_pct` | Percentual de moradores brancos em 2010. |

## data/processed/sensibilidade_limiar.csv

Quanto o resultado muda se o corte de "esvaziado" for outro. Mostra que a conclusão não depende do 80%.

| Coluna | Descrição |
|---|---|
| `threshold` | Fração da população de 2010 que sobrou em 2022 abaixo da qual o setor conta como esvaziado (0,2 = perdeu mais de 80%). |
| `sectors` | Setores esvaziados com esse corte. |
| `pop_2010` | Moradores desses setores em 2010. |
| `households_2010` | Domicílios desses setores em 2010. |
| `pop_2022_est` | Moradores estimados desses setores em 2022. |

## data/processed/setores_esvaziados_fora_dos_bairros.csv

Setores esvaziados que ficam fora dos cinco bairros atingidos, agrupados por bairro. Servem para
checar se o esvaziamento é um fenômeno da área de risco ou da cidade toda.

| Coluna | Descrição |
|---|---|
| `NM_BAIRRO` | Bairro. |
| `pop_2010` | Moradores desses setores em 2010. |
| `pop_2022_est` | Moradores estimados desses setores em 2022. |
| `sectors` | Número de setores esvaziados no bairro. |

## data/processed/summary.json

Os números principais da análise, usados no README, nos gráficos e no artigo: população da cidade e
dos bairros atingidos em 2010 e 2022, variação percentual, população esperada se os bairros tivessem
seguido o resto da cidade, domicílios vagos e totais da área esvaziada.

## data/processed/*.geojson

- `bairros_maceio.geojson`: limites simplificados dos bairros com `bairro`, `affected`, `pop_2010`, `pop_2022` e `change_pct`, em SIRGAS 2000 (EPSG:4674).
- `setores_bairros_atingidos.geojson`: setores de 2010 dos bairros atingidos com as colunas de `setores_2010_2022.csv`, no mesmo sistema de coordenadas.

## data/curated/money.csv

Valores em dinheiro ligados ao caso: multas, acordos, pagamentos, provisões e estimativas.

| Coluna | Descrição |
|---|---|
| `id` | Identificador curto da linha. |
| `category` | `fine` (multa), `agreement` (acordo), `paid` (pago), `provision` (provisão contábil), `estimate` (estimativa) ou `claim` (valor pedido na Justiça). |
| `label_pt` | Descrição em português. |
| `label_en` | Descrição em inglês. |
| `amount_brl` | Valor em reais, sem correção. |
| `date` | Data do valor ou da fonte. |
| `status` | Situação do valor (por exemplo, contestado pela empresa). |
| `source_name` | Nome da fonte. |
| `source_url` | Link da fonte. |

## data/curated/pcf_paid_over_time.csv

Valor acumulado pago aos moradores ao longo do tempo (indenizações, auxílios e honorários, conforme cada fonte).

| Coluna | Descrição |
|---|---|
| `date` | Data do balanço. |
| `paid_brl` | Total pago até a data, em reais. |
| `note` | Observação sobre o número. |
| `source_url` | Link da fonte. |

## data/curated/timeline.csv

Linha do tempo do caso.

| Coluna | Descrição |
|---|---|
| `date` | Data do evento. |
| `event_pt` | Evento em português. |
| `event_en` | Evento em inglês. |
| `source_url` | Link da fonte. |

## data/curated/cavities.csv

Situação das cavidades de extração de sal-gema.

| Coluna | Descrição |
|---|---|
| `status_en` | Situação em inglês. |
| `status_pt` | Situação em português. |
| `count` | Número de cavidades nessa situação. |
| `cavities` | Números das cavidades, separados por vírgula. |

## data/curated/insar_published.csv

Medidas de afundamento do solo por satélite (InSAR) publicadas em artigo científico.

| Coluna | Descrição |
|---|---|
| `metric` | Nome da medida. |
| `value` | Valor. |
| `unit` | Unidade. |
| `note` | O que a medida significa. |
| `source_url` | Link do artigo. |
