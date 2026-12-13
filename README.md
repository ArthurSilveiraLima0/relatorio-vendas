# Relatório de Vendas Consolidado

![CI](https://github.com/ArthurSilveiraLima0/relatorio-vendas/actions/workflows/ci.yml/badge.svg)

> Consolida 12 planilhas mensais de vendas em um relatório único com totais por produto e ranking dos 10 mais vendidos.

## O problema

Uma loja recebe 12 planilhas mensais de vendas em Excel e gasta horas juntando tudo à mão para saber quais produtos venderam mais no ano.

## A solução

Este projeto lê as 12 planilhas `.xlsx` de uma pasta, valida os dados (produto e quantidade), agrupa por produto ignorando maiúsculas/minúsculas e espaços, soma as quantidades, gera o ranking dos 10 mais vendidos (desempate por ordem alfabética) e salva tudo em um único arquivo `relatorio.xlsx` com duas abas: **Totais** e **Top 10**. Linhas inválidas e avisos vão para a aba **Alertas**.

## Demonstração

```bash
# Gera dados de exemplo (12 planilhas com alguns erros propositais)
uv run python scripts/gerar_dados_exemplo.py

# Roda a consolidação
uv run python -m automacao --pasta dados_exemplo --saida relatorio.xlsx
```

Saída esperada:
```
Relatório gerado com sucesso: relatorio.xlsx
```

![Aba Top 10 do relatório consolidado mostrando ranking dos 10 produtos mais vendidos com posição, nome do produto e quantidade total](docs/exemplo.png)

O arquivo `relatorio.xlsx` terá:
- **Totais**: todos os produtos com quantidade total (ordenados alfabeticamente)
- **Top 10**: ranking dos 10 mais vendidos (posição, produto, quantidade)
- **Alertas**: linhas com quantidade vazia, negativa, texto, ou avisos gerais

## Como instalar

```bash
git clone https://github.com/ArthurSilveiraLima0/relatorio-vendas.git
cd relatorio-vendas
uv sync
cp .env.example .env
```

## Como usar

```bash
# Opção 1: usar dados de exemplo
uv run python scripts/gerar_dados_exemplo.py
uv run python -m automacao --pasta dados_exemplo --saida relatorio.xlsx

# Opção 2: usar seus próprios arquivos
uv run python -m automacao --pasta /caminho/para/planilhas --saida relatorio.xlsx
```

### Argumentos da CLI

| Argumento | Obrigatório | Descrição |
|-----------|-------------|-----------|
| `--pasta` | Sim | Diretório contendo os 12 arquivos `.xlsx` mensais |
| `--saida` | Sim | Caminho do arquivo de saída `.xlsx` (ex: `relatorio.xlsx`) |

## Configuração

O arquivo `.env.example` está vazio — não há segredos necessários. Mantenha `.env` no `.gitignore`.

## Estrutura do projeto

```text
src/
  automacao/
    __init__.py
    consolidacao.py   # Lógica principal
    cli.py            # Interface de linha de comando
scripts/
  gerar_dados_exemplo.py  # Gera 12 planilhas fictícias em dados_exemplo/
tests/
  test_consolidacao.py    # Testes com pytest
dados_exemplo/            # Planilhas fictícias de exemplo (geradas pelo script)
```

## Testes

```bash
uv run pytest
```

Cobertura:
- Normalização de nomes (maiúsculas, espaços)
- Validação de quantidade (vazio, negativo, texto, zero)
- Leitura de planilha com erros
- Consolidação somando quantidades do mesmo produto
- Ranking ordenado por quantidade decrescente
- Desempate por ordem alfabética
- Limite de 10 no ranking
- Geração de relatório com abas corretas
- Aba Alertas quando há problemas

## Como adaptar para o seu negócio

- Altere `normalizar_nome_produto` se usar SKU/código em vez de nome
- Ajuste `validar_quantidade` se aceitar decimais ou valores financeiros (atualmente aceita apenas inteiros >= 0, incluindo "10.0" e 10.0; valores como 3.14 são rejeitados)
- Modifique `gerar_ranking` para rankear por faturamento (preço × quantidade)
- Personalize `escrever_relatorio` para adicionar formatação, gráficos ou abas extras

## Decisões registradas

| Decisão | Critério adotado |
|---------|------------------|
| "Mais vendido" | Quantidade de unidades (não valor financeiro) |
| Desempate no ranking | Ordem alfabética do nome do produto (case-insensitive) |
| Entrada | 12 arquivos `.xlsx` numa pasta, colunas "Produto" e "Quantidade" |
| Saída | Um `relatorio.xlsx` com abas "Totais" e "Top 10", cabeçalho em negrito |
| Nomes de produto | Normalizados com `strip()` + `casefold()` (ignora maiúsculas/minúsculas e espaços nas pontas) |
| Dados inválidos | Não ignorados silenciosamente: registrados na aba "Alertas" com arquivo, linha, produto, valor lido e motivo |
| Quantidades válidas | Apenas inteiros >= 0 (aceita "10.0" e 10.0; rejeita 3.14, negativos, vazios, texto) |

## Licença

MIT