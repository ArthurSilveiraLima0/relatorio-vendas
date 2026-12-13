# Relatório de Entrega — Consolidador de Vendas

## O que foi feito

Este programa resolve o problema de juntar 12 planilhas mensais de vendas (janeiro a dezembro) em um único relatório. Antes, alguém precisava abrir cada arquivo, copiar os dados e somar à mão — um trabalho que levava horas e podia ter erros.

Agora, basta colocar os 12 arquivos `.xlsx` numa pasta e rodar um comando. O programa:

1. **Lê todas as 12 planilhas** de uma vez
2. **Valida os dados** — verifica se o produto tem nome e se a quantidade é um número inteiro positivo (ex.: 10, "10.0" são aceitos; 3.14, -5, "abc" ou vazios são rejeitados)
3. **Agrupa por produto** — "CAMISETA", "camiseta" e " Camiseta " viram o mesmo produto
4. **Soma as quantidades** de cada produto ao longo do ano
5. **Gera o ranking dos 10 mais vendidos** (desempate por ordem alfabética)
6. **Cria um arquivo Excel** com três abas:
   - **Totais**: todos os produtos com suas quantidades totais (ordem alfabética)
   - **Top 10**: ranking dos 10 mais vendidos com posição, produto e quantidade
   - **Alertas**: lista de problemas encontrados (quantidades inválidas, produtos sem nome, avisos de arquivos faltando)

**Nada é ignorado silenciosamente** — todo problema aparece na aba Alertas para você revisar.

---

## Como usar (passo a passo)

### 1. Preparar os arquivos

Coloque os 12 arquivos `.xlsx` (um por mês) numa pasta. Cada arquivo deve ter duas colunas:
- **Produto** — nome do produto
- **Quantidade** — número inteiro (ex.: 10, 25, "10.0")

Exemplo de estrutura:
```
/suapasta/
  vendas_janeiro.xlsx
  vendas_fevereiro.xlsx
  ...
  vendas_dezembro.xlsx
```

> **Importante:** O programa espera exatamente 12 arquivos `.xlsx`. Se houver mais ou menos, ele avisa na aba Alertas, mas processa todos os que existirem.

### 2. Instalar (uma única vez)

```bash
# 1. Baixar o projeto
git clone https://github.com/ArthurSilveiraLima0/relatorio-vendas.git
cd relatorio-vendas

# 2. Instalar dependências (precisa ter o 'uv' instalado)
uv sync

# 3. Copiar arquivo de configuração (não tem segredos, é só padrão)
cp .env.example .env
```

### 3. Rodar a consolidação

```bash
# Com seus arquivos
uv run python -m automacao --pasta /caminho/da/sua/pasta --saida relatorio.xlsx
```

### 4. Ver o resultado

Abra o arquivo `relatorio.xlsx` no Excel. Você verá três abas no rodapé:

- **Totais** → lista completa de todos os produtos vendidos no ano
- **Top 10** → os 10 produtos que mais venderam (com posição 1 a 10)
- **Alertas** → problemas encontrados (revise esta aba!)

---

## Exemplo prático

```bash
# 1. Gerar dados de exemplo para testar (cria 12 planilhas em dados_exemplo/)
uv run python scripts/gerar_dados_exemplo.py

# 2. Rodar a consolidação
uv run python -m automacao --pasta dados_exemplo --saida relatorio.xlsx

# 3. Abrir o relatorio.xlsx no Excel
```

---

## Limitações conhecidas

| Limitação | Impacto | Solução futura |
|-----------|---------|----------------|
| Só aceita arquivos `.xlsx` (não `.xls` ou `.csv`) | Arquivos antigos do Excel precisam ser convertidos | Converter para `.xlsx` antes de usar |
| Quantidades devem ser números inteiros | Não aceita decimais como 10.5 ou valores financeiros (R$) | Ajustar `validar_quantidade` se necessário |
| Colunas devem se chamar exatamente "Produto" e "Quantidade" | Planilhas com nomes diferentes dão erro | Padronizar nomes das colunas nas planilhas de origem |
| Não trata devoluções/cancelamentos (valores negativos são rejeitados) | Devoluções precisam ser tratadas antes | Pré-processar planilhas ou ajustar validação |
| Não identifica produtos por SKU/código, só pelo nome | Nomes com digitação diferente podem virar produtos separados | Usar SKU ou melhorar normalização |
| Processa tudo em memória | Pode ser lento com arquivos muito grandes (milhares de linhas) | Otimizar para streaming se necessário |

---

## Próximos passos sugeridos

1. **Validação com dados reais** — rodar com as planilhas reais do cliente e conferir a aba Alertas
2. **Ajuste de validação** — se houver quantidades decimais ou valores financeiros, adaptar `validar_quantidade`
3. **Identificação por SKU** — se os produtos têm código único, trocar a normalização por SKU
4. **Tratamento de devoluções** — definir regra: ignorar negativos, subtrair, ou registrar à parte
5. **Relatório visual** — adicionar gráficos, formatação condicional ou aba de resumo executivo
6. **Automação completa** — agendar execução mensal via cron/Task Scheduler

---

## Suporte

Para dúvidas ou ajustes, consulte o arquivo `README.md` (documentação técnica completa) ou entre em contato com a equipe de desenvolvimento.

---

**Versão:** 1.0.0  
**Data:** Dezembro 2026  
**Licença:** MIT