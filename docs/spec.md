# Especificação — Relatório consolidado de vendas

## 1. Objetivo

Consolidar as vendas registradas nas 12 planilhas mensais em Excel em um único relatório.  
O relatório deverá apresentar o total por produto e o ranking dos 10 produtos mais vendidos no período.

## 2. Requisitos funcionais

1. Ler as 12 planilhas de vendas mensais, contemplando todos os meses do período informado pelo cliente.
2. Identificar e validar os dados necessários em cada planilha, especialmente produto e quantidade vendida.
3. Consolidar os registros dos 12 meses em uma base única, sem alterar os arquivos de origem.
4. Agrupar as vendas por produto e calcular o total de unidades vendidas de cada produto em todo o período.
5. Gerar o ranking dos produtos mais vendidos, ordenado pela quantidade total em ordem decrescente.
6. Limitar o ranking aos 10 primeiros produtos; caso existam menos de 10 produtos, apresentar todos.
7. Exibir no ranking a posição, o produto e a quantidade total vendida, aplicando o critério de desempate que for acordado com o cliente.
8. Gerar um único relatório contendo o total consolidado de todos os produtos e o ranking dos 10 mais vendidos.
9. Informar de forma clara problemas que impeçam a consolidação, como arquivo ausente, coluna obrigatória não encontrada ou dados inválidos, sem ignorar inconsistências silenciosamente.

## 3. Requisitos não funcionais

- **Desempenho:** processar as 12 planilhas em uma única execução, sem exigir consolidação manual mês a mês. Como o volume de registros e o tamanho dos arquivos não foram informados, uma meta objetiva de tempo deverá ser definida após a análise das planilhas reais.
- **Formato de entrada:** 12 planilhas mensais em Excel, preferencialmente em `.xlsx`, com estrutura e nomes de colunas padronizados. A necessidade de suporte a `.xls` ou a layouts diferentes deverá ser confirmada.
- **Formato de saída:** um único arquivo, inicialmente proposto em Excel (`.xlsx`), com uma aba ou seção para os totais por produto e outra para o ranking. O formato final deverá ser confirmado com o cliente.
- **Ambiente:** execução local em computador com acesso aos arquivos, sem necessidade de envio dos dados a serviços externos. Sistema operacional, tecnologia e eventual necessidade de interface gráfica ainda deverão ser definidos.
- **Reprodutibilidade:** o processamento dos mesmos arquivos, sem alterações, deverá produzir os mesmos resultados.

## 4. Entradas e saídas esperadas, com exemplos

Os exemplos abaixo são ilustrativos e assumem que “mais vendido” significa maior quantidade de unidades vendidas. Para simplificar, mostram apenas dois meses; o processamento real deverá considerar os 12 meses.

### Entrada

Arquivo `vendas_janeiro.xlsx`:

| Produto | Quantidade |
|---|---:|
| Camiseta | 10 |
| Calça | 4 |

Arquivo `vendas_fevereiro.xlsx`:

| Produto | Quantidade |
|---|---:|
| Camiseta | 7 |
| Boné | 12 |

### Saída — total por produto

| Produto | Quantidade total |
|---|---:|
| Boné | 12 |
| Calça | 4 |
| Camiseta | 17 |

### Saída — ranking dos mais vendidos

| Posição | Produto | Quantidade total |
|---:|---|---:|
| 1 | Camiseta | 17 |
| 2 | Boné | 12 |
| 3 | Calça | 4 |

Neste exemplo há apenas três produtos, portanto o ranking apresenta os três. Quando houver 10 ou mais produtos, somente os 10 primeiros deverão aparecer no ranking, sem prejuízo da listagem completa dos totais por produto.

## 5. Critérios de aceite

1. O relatório for gerado a partir das 12 planilhas fornecidas, sem omissão ou inclusão indevida de meses.
2. Para uma amostra de produtos, os totais apresentados conferem com a soma calculada independentemente a partir dos arquivos de origem.
3. Todos os produtos válidos presentes nas planilhas aparecem na consolidação, cada um com um único total consolidado, respeitada a regra de identificação acordada.
4. O ranking está em ordem decrescente de quantidade vendida, contém no máximo 10 produtos e aplica corretamente o critério de desempate definido.
5. O relatório único pode ser aberto e compreendido pelo cliente e contém tanto os totais por produto quanto o ranking.
6. Uma nova execução com os mesmos arquivos produz os mesmos resultados.
7. Arquivos ausentes, colunas obrigatórias não encontradas e dados inválidos são sinalizados de forma clara, sem geração silenciosa de um relatório incompleto.
8. Os arquivos originais permanecem inalterados após o processamento.

## 6. Dúvidas para perguntar ao cliente antes de começar

1. As 12 planilhas são 12 arquivos separados ou 12 abas em um mesmo arquivo? A qual ano ou período elas correspondem?
2. Todas possuem o mesmo layout? Quais são os nomes das abas e das colunas, e em qual linha começam os dados?
3. “Total por produto” significa somente quantidade de unidades vendidas, valor financeiro das vendas ou ambos?
4. O ranking dos mais vendidos deve usar quantidade de unidades ou valor faturado como critério?
5. Existe um código ou SKU único por produto? Como devem ser tratados nomes com diferenças de digitação, acentuação ou grafia?
6. Devoluções, cancelamentos e descontos aparecem nas planilhas? Como devem afetar os totais e o ranking?
7. Como devem ser tratadas linhas duplicadas, produtos sem identificação, quantidades vazias, zero ou negativas e registros não numéricos?
8. Qual regra deve ser usada em caso de empate na 10ª posição ou nas demais posições: ordem alfabética, outro critério ou inclusão de todos os empatados?
9. Qual deve ser o formato e o layout do relatório final: Excel, PDF ou outro? Há necessidade de gráficos, identidade visual ou valores financeiros?
10. Qual é o volume aproximado de linhas e o tamanho dos arquivos? Em qual sistema operacional e ambiente o processamento deverá ser executado?

## 7. Estimativa de esforço e riscos

### Estimativa preliminar

Estimativa de **2 a 4 dias úteis**, após o recebimento das respostas e de planilhas de exemplo, considerando arquivos com layout padronizado e dados majoritariamente consistentes.

| Atividade | Esforço estimado |
|---|---:|
| Análise das planilhas e definição das regras | 0,5 a 1 dia |
| Preparação da consolidação e geração do relatório | 1 a 2 dias |
| Testes com os 12 meses, validação e ajustes | 0,5 a 1 dia |

A estimativa não inclui limpeza extensa de dados, tratamento de muitos layouts diferentes, desenvolvimento de interface gráfica ou integração com outros sistemas. Se a necessidade for apenas uma entrega pontual, e não uma solução reutilizável, o esforço poderá ser menor.

### Riscos

- **Layouts divergentes:** diferenças de colunas, abas, cabeçalhos ou formatos entre os meses podem aumentar o esforço de adaptação e validação.
- **Identificação inconsistente de produtos:** ausência de SKU e variações nos nomes podem gerar totais duplicados ou agrupamentos incorretos.
- **Qualidade dos dados:** duplicidades, células vazias, fórmulas, valores inválidos e registros de devolução podem distorcer os resultados.
- **Regras de negócio indefinidas:** critérios de totalização, desempate e tratamento de cancelamentos precisam ser fechados antes da validação final.
- **Arquivos ausentes ou incompletos:** a falta de um mês ou de registros compromete o consolidado anual.
- **Volume e compatibilidade:** arquivos muito grandes, formatos antigos ou recursos específicos do Excel podem afetar desempenho e leitura.
