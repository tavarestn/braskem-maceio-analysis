# Deslocamento populacional induzido por subsidência em Maceió (AL): uma medição com dados abertos dos Censos 2010 e 2022

*Rascunho de artigo / base para TCC ou iniciação científica. Autor: Antonio Tavares. Versão de dezembro de 2026.*

## Resumo

A extração de sal-gema em Maceió (AL) está associada, segundo o Serviço Geológico do Brasil (2019),
ao afundamento do solo em bairros da capital, que levou à desocupação de áreas de Pinheiro, Mutange,
Bebedouro, Bom Parto e Farol. Este trabalho mede o deslocamento populacional com dados abertos,
comparando os Censos Demográficos de 2010 e 2022 em dois níveis: bairro e setor censitário. Como os
setores mudaram entre os censos, a população de 2022 é transferida para a malha de 2010 por
interpolação areal. Os cinco bairros atingidos passaram de 61.497 para 32.296 moradores (−47,5%),
enquanto o restante do município cresceu 6,6%. No nível de setor, 33 setores de 2010, com 26.952
moradores e 7.783 domicílios, perderam mais de 80% da população; a estimativa para 2022 nesses setores
é de 394 pessoas. O resultado é estável a variações do limiar (25,7 mil a 30,5 mil pessoas). O perfil
de 2010 dos moradores da área esvaziada (renda média do responsável de R$ 1.304; 59% pretos ou pardos)
é próximo da média municipal. O trabalho também reúne, com fonte, os valores públicos de multas,
acordos, pagamentos e estimativas de dano.

**Palavras-chave:** subsidência; deslocamento populacional; Censo Demográfico; interpolação areal;
dados abertos; Maceió.

## 1. Introdução

Desastres de origem tecnológica, como os associados à mineração, produzem deslocamentos que raramente
são medidos com dados públicos e reprodutíveis. No caso de Maceió, os números de desocupação vêm em
geral da própria empresa responsável pelo programa de compensação ou de órgãos envolvidos no processo.
O Censo 2022, por ter sido realizado depois da maior parte da desocupação, permite uma medição
independente.

**Pergunta de pesquisa.** Quantas pessoas deixaram as áreas afetadas, onde exatamente, e qual era o
perfil socioeconômico desses moradores antes do evento?

**Contribuições.** (i) Medição do deslocamento em nível de bairro e de setor censitário com dados
abertos do IBGE; (ii) perfil de 2010 dos moradores das áreas esvaziadas; (iii) base de dados com fonte
para cada valor financeiro citado no debate público; (iv) código aberto e testes automatizados que
permitem reproduzir tudo.

## 2. Contexto

O tremor de magnitude 2,4 de 3 de março de 2018, somado a chuvas fortes em fevereiro do mesmo ano,
intensificou rachaduras no Pinheiro. Em 2019 o Serviço Geológico do Brasil associou o fenômeno à
mineração. O Mapa de Linhas de Ações Prioritárias da Defesa Civil passou por cinco versões entre 2019 e
2023, e o Programa de Compensação Financeira e Apoio à Realocação foi homologado em janeiro de 2020.
Em junho de 2026, a Justiça Federal aceitou denúncia do Ministério Público Federal e tornou a empresa ré
em ação penal, ainda sem julgamento.

Estudos de interferometria por radar (InSAR, Sentinel-1) indicam que a subsidência em Maceió entre 2016
e 2024 não se limita à bacia de mineração: cerca de 54,8 km² apresentam afundamento de pelo menos
3 mm/ano, dos quais 8,6 km² estão na macroárea central de mineração (Lima et al., 2025). Esses dados
são usados aqui apenas como contexto (ver Seção 6).

## 3. Dados

| Base | Uso | Fonte |
|---|---|---|
| Censo 2010, Resultados do Universo por setor (Básico, Pessoa03, Pessoa13) | População, domicílios, renda do responsável, cor ou raça | IBGE |
| Malha de setores censitários 2010 (AL) | Geometria de 2010 | IBGE |
| Censo 2022, Agregados por setor e por bairro (Básico) | População, domicílios, domicílios ocupados | IBGE |
| Malhas de setores e de bairros 2022 | Geometria de 2022 | IBGE |
| Valores financeiros e linha do tempo | Multas, acordos, pagamentos, estimativas | Documentos públicos, um link por linha em `data/curated/` |

Todos os arquivos do IBGE são baixados automaticamente por `scripts/build.py`.

## 4. Método

**4.1 Nível de bairro.** A população de 2010 é somada dos setores por bairro; a de 2022 vem dos
agregados por bairro. Os nomes são comparados sem acentos e sem diferença de maiúsculas; os 50 bairros
coincidem. Define-se como *atingidos* os cinco bairros citados nos acordos e no mapa da Defesa Civil. O
contrafactual simples supõe que os bairros atingidos teriam crescido à mesma taxa do restante da cidade.

**4.2 Nível de setor.** Como a malha de setores mudou entre 2010 e 2022, a população de cada setor de
2022 é distribuída entre os setores de 2010 com que se sobrepõe, na proporção da área de interseção
(interpolação areal, em projeção métrica SIRGAS 2000 / UTM 25S). Um setor de 2010 é classificado como
*esvaziado* se tinha ao menos 50 moradores e a população interpolada de 2022 é inferior a 20% da de 2010.
A *área esvaziada* é o conjunto dos setores esvaziados dentro dos cinco bairros atingidos.

**4.3 Perfil.** Para cada zona (área esvaziada, restante dos bairros atingidos, restante da cidade)
calculam-se, com dados de 2010: população, domicílios, renda média mensal do responsável pelo domicílio
(média ponderada pelo número de domicílios, valores nominais de 2010) e proporção de pessoas pretas ou
pardas.

**4.4 Validação.** (i) A soma dos setores de 2010 reproduz a população oficial do município
(932.748); (ii) a interpolação preserva o total de 2022 com erro inferior a 1%; (iii) sensibilidade ao
limiar de 10%, 20%, 30% e 50%; (iv) comparação com setores esvaziados fora dos bairros atingidos. Todos
os itens são testes automatizados no repositório.

## 5. Resultados

**5.1 Bairros.** Mutange passou de 2.632 moradores para zero; Bebedouro perdeu 89%, Pinheiro 72% e
Bom Parto 38%. O Farol, que tem apenas parte do território na área de risco, cresceu 6%. No conjunto,
os bairros atingidos perderam 29.201 moradores; pelo contrafactual, faltam 33.288 pessoas. A proporção
de domicílios não ocupados é de 22,8% nos bairros atingidos e de 16,4% no restante da cidade.

**5.2 Setores.**

| Limiar (fração de 2010 que restou) | Setores | Moradores em 2010 | Domicílios em 2010 | Estimativa 2022 |
|---|---|---|---|---|
| < 10% | 32 | 25.677 | 7.371 | 185 |
| **< 20% (principal)** | **33** | **26.952** | **7.783** | **394** |
| < 30% | 34 | 27.631 | 7.981 | 580 |
| < 50% | 38 | 30.529 | 8.827 | 1.613 |

Fora dos bairros atingidos, setores que cumprem o mesmo critério somam 4.103 moradores em 2010,
espalhados em poucos bairros (Jaraguá, Vergel do Lago, Cidade Universitária e outros). O esvaziamento
é, portanto, fortemente concentrado na área afetada.

**5.3 Perfil.**

| Zona | Moradores 2010 | Renda média do responsável (R$ 2010) | Pretos ou pardos |
|---|---|---|---|
| Área esvaziada | 26.952 | 1.304 | 59,4% |
| Restante dos bairros atingidos | 34.545 | 1.849 | 55,9% |
| Restante da cidade | 871.251 | 1.325 | 62,0% |

A área esvaziada não era uma área de alta renda: seu perfil é próximo da média municipal. A renda mais
alta do restante dos bairros atingidos vem sobretudo do Farol (R$ 2.565) e da parte do Pinheiro que não
foi esvaziada (R$ 2.399). Dentro da área esvaziada há forte heterogeneidade: no Mutange e na parte
esvaziada do Bom Parto a renda média do responsável era de cerca de R$ 560 a R$ 590.

## 6. Limitações

1. **Interpolação areal** supõe distribuição uniforme da população dentro de cada setor de 2022.
2. **A área esvaziada é observada, não oficial.** Ela é inferida da queda de população, e não do
   polígono do Mapa de Linhas de Ações Prioritárias, que não estava disponível em formato vetorial
   aberto. É um limite inferior: áreas desocupadas parcialmente ficam abaixo do limiar.
3. **2010 não é 2018.** A população em 2018, ano do tremor, era diferente da de 2010; o Censo 2010 é o
   dado mais próximo disponível nesse nível de detalhe.
4. **Imóveis e pessoas são unidades diferentes.** O programa de compensação contabiliza imóveis (cerca
   de 14,5 mil), incluindo comerciais, o que não é diretamente comparável a domicílios do Censo.
5. **Valores financeiros** são nominais e de naturezas diferentes (multas, acordos, pagamentos,
   pedidos, estimativas) e não devem ser somados.
6. **Dados de InSAR** não foram processados aqui; os números citados são do estudo publicado.

## 7. Trabalhos futuros

- Vetorizar o Mapa de Linhas de Ações Prioritárias (versão 5) e repetir a análise com a área oficial.
- Cruzar a área esvaziada com as classes de velocidade de subsidência do InSAR.
- Usar o arquivo de histórico de formação de setores do IBGE (2010–2022) como alternativa à
  interpolação areal.
- Analisar para onde foram os moradores, com dados de matrícula escolar ou de cadastro, quando
  disponíveis em formato agregado.

## Referências

- IBGE. Censo Demográfico 2010: Resultados do Universo, agregados por setores censitários.
- IBGE. Censo Demográfico 2022: agregados por setores censitários e por bairros; malhas territoriais.
- Serviço Geológico do Brasil (CPRM). *Estudos sobre a instabilidade do terreno nos bairros Pinheiro,
  Mutange e Bebedouro, Maceió (AL)*. Rio de Janeiro, maio de 2019.
- Lima, T. A. S.; Vassileva, M. S.; Xia, Z.; Simões, S. J. C. Beyond Salt Mining: Urban Subsidence
  Hotspots Characterization in Maceió (Brazil), 2016–2024. *Remote Sensing*, 17(24), 3974, 2025.
- Senado Federal. Relatório final da CPI da Braskem, 2024.
- Braskem S.A. Earnings releases 3T25 e 2T26 (Form 6-K, SEC).
- Demais fontes jornalísticas e institucionais: ver `data/curated/*.csv`.
