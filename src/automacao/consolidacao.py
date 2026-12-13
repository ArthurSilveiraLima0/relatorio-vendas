"""Módulo de consolidação de planilhas de vendas."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

import pandas as pd
from openpyxl.styles import Alignment, Font

NUM_MESES_ESPERADOS = 12
LIMITE_RANKING = 10


class LinhaInvalida(NamedTuple):
    """Representa uma linha com dados inválidos."""

    arquivo: str
    linha: int
    produto: str
    quantidade: str
    motivo: str


def normalizar_nome_produto(nome: str) -> str:
    """Normaliza o nome do produto: strip e casefold."""
    return nome.strip().casefold()


def validar_quantidade(valor: object) -> tuple[bool, int | None, str]:
    """
    Valida se o valor é uma quantidade válida (inteiro >= 0).
    Aceita inteiros, floats que representam inteiros (ex: 10.0, "10.0").

    Returns:
        (eh_valido, quantidade, mensagem_erro)
    """
    if pd.isna(valor):
        return False, None, "Quantidade vazia"
    if isinstance(valor, str) and valor.strip() == "":
        return False, None, "Quantidade vazia"

    try:
        if isinstance(valor, float):
            if not valor.is_integer():
                return False, None, f"Quantidade não inteira: {valor!r}"
            qtd = int(valor)
        elif isinstance(valor, str):
            try:
                fval = float(valor)
            except ValueError:
                return False, None, f"Quantidade não numérica: {valor!r}"
            if not fval.is_integer():
                return False, None, f"Quantidade não inteira: {valor!r}"
            qtd = int(fval)
        else:
            qtd = int(valor)
    except (ValueError, TypeError):
        return False, None, f"Quantidade não numérica: {valor!r}"

    if qtd < 0:
        return False, None, f"Quantidade negativa: {qtd}"
    return True, qtd, ""


def ler_planilha(caminho: Path) -> tuple[list[tuple[str, str, int]], list[LinhaInvalida]]:
    """
    Lê uma planilha de vendas e retorna dados válidos e linhas inválidas.

    Args:
        caminho: Caminho para o arquivo .xlsx

    Returns:
        Tupla (dados_validos, linhas_invalidas)
        dados_validos: lista de (produto_normalizado, produto_original, quantidade)
        linhas_invalidas: lista de LinhaInvalida
    """
    df = pd.read_excel(caminho, dtype=str)
    colunas_esperadas = {"Produto", "Quantidade"}
    colunas_encontradas = set(df.columns.str.strip())
    if not colunas_esperadas.issubset(colunas_encontradas):
        faltando = colunas_esperadas - colunas_encontradas
        raise ValueError(f"Arquivo {caminho.name}: colunas obrigatórias ausentes: {faltando}")

    dados_validos: list[tuple[str, str, int]] = []
    linhas_invalidas: list[LinhaInvalida] = []

    for idx, row in df.iterrows():
        qtd_raw = row["Quantidade"]

        eh_valido, qtd, motivo = validar_quantidade(qtd_raw)
        if not eh_valido:
            produto_raw = str(row["Produto"]).strip() if not pd.isna(row["Produto"]) else ""
            linhas_invalidas.append(
                LinhaInvalida(
                    arquivo=caminho.name,
                    linha=idx + 2,
                    produto=produto_raw,
                    quantidade=str(qtd_raw),
                    motivo=motivo,
                )
            )
            continue

        if pd.isna(row["Produto"]):
            linhas_invalidas.append(
                LinhaInvalida(
                    arquivo=caminho.name,
                    linha=idx + 2,
                    produto="",
                    quantidade=str(qtd_raw),
                    motivo="Produto vazio",
                )
            )
            continue

        produto_raw = str(row["Produto"]).strip()
        if produto_raw == "":
            linhas_invalidas.append(
                LinhaInvalida(
                    arquivo=caminho.name,
                    linha=idx + 2,
                    produto="",
                    quantidade=str(qtd_raw),
                    motivo="Produto vazio",
                )
            )
            continue

        produto_norm = normalizar_nome_produto(produto_raw)
        dados_validos.append((produto_norm, produto_raw, qtd))

    return dados_validos, linhas_invalidas


def consolidar_vendas(pasta: Path) -> tuple[dict[str, tuple[str, int]], list[LinhaInvalida], list[str]]:
    """
    Consolida todas as planilhas .xlsx da pasta.

    Args:
        pasta: Diretório contendo os 12 arquivos .xlsx

    Returns:
        Tupla (totais_por_produto, linhas_invalidas, avisos)
        totais_por_produto: dict {produto_normalizado: (produto_original, quantidade_total)}
        linhas_invalidas: lista de todas as linhas inválidas encontradas
        avisos: lista de mensagens de aviso (arquivos ausentes, etc.)
    """
    arquivos_xlsx = sorted(pasta.glob("*.xlsx"))
    if len(arquivos_xlsx) != NUM_MESES_ESPERADOS:
        avisos = [
            (
                f"Esperados {NUM_MESES_ESPERADOS} arquivos .xlsx, "
                f"encontrados {len(arquivos_xlsx)} em {pasta}"
            )
        ]
    else:
        avisos = []

    totais: dict[str, tuple[str, int]] = {}
    todas_linhas_invalidas: list[LinhaInvalida] = []

    for arquivo in arquivos_xlsx:
        try:
            dados, invalidos = ler_planilha(arquivo)
            for prod_norm, prod_orig, qtd in dados:
                if prod_norm in totais:
                    orig, total = totais[prod_norm]
                    totais[prod_norm] = (orig, total + qtd)
                else:
                    totais[prod_norm] = (prod_orig, qtd)
            todas_linhas_invalidas.extend(invalidos)
        except (ValueError, KeyError, PermissionError, OSError, pd.errors.EmptyDataError) as e:
            avisos.append(f"Erro ao processar {arquivo.name} ({type(e).__name__}): {e}")

    return totais, todas_linhas_invalidas, avisos


def gerar_ranking(totais: dict[str, tuple[str, int]], limite: int = LIMITE_RANKING) -> list[tuple[int, str, int]]:
    """
    Gera ranking dos produtos mais vendidos.

    Args:
        totais: Dict {produto_normalizado: (produto_original, quantidade_total)}
        limite: Número máximo de produtos no ranking

    Returns:
        Lista de (posição, produto_original, quantidade) ordenada
    """
    itens = sorted(
        totais.items(),
        key=lambda x: (-x[1][1], x[0]),
    )
    ranking = [(i + 1, orig, qtd) for i, (_, (orig, qtd)) in enumerate(itens[:limite])]
    return ranking


def escrever_relatorio(
    totais: dict[str, tuple[str, int]],
    ranking: list[tuple[int, str, int]],
    linhas_invalidas: list[LinhaInvalida],
    avisos: list[str],
    saida: Path,
) -> None:
    """
    Escreve o relatório final em Excel com duas abas.

    Args:
        totais: Dict {produto_normalizado: (produto_original, quantidade_total)}
        ranking: Lista de (posição, produto_original, quantidade)
        linhas_invalidas: Lista de linhas com dados inválidos
        avisos: Lista de avisos gerais
        saida: Caminho do arquivo de saída
    """
    with pd.ExcelWriter(saida, engine="openpyxl") as writer:
        aba_totais = pd.DataFrame(
            [(orig, qtd) for _, (orig, qtd) in sorted(totais.items())],
            columns=["Produto", "Quantidade total"],
        )
        aba_totais.to_excel(writer, sheet_name="Totais", index=False)

        aba_ranking = pd.DataFrame(ranking, columns=["Posição", "Produto", "Quantidade total"])
        aba_ranking.to_excel(writer, sheet_name="Top 10", index=False)

        if linhas_invalidas or avisos:
            linhas_alerta = []
            for aviso in avisos:
                linhas_alerta.append({"Tipo": "Aviso geral", "Detalhe": aviso})
            for inv in linhas_invalidas:
                linhas_alerta.append(
                    {
                        "Tipo": "Linha inválida",
                        "Arquivo": inv.arquivo,
                        "Linha": inv.linha,
                        "Produto": inv.produto,
                        "Quantidade lida": inv.quantidade,
                        "Motivo": inv.motivo,
                    }
                )
            df_alertas = pd.DataFrame(linhas_alerta)
            df_alertas.to_excel(writer, sheet_name="Alertas", index=False)

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            for cell in ws[1]:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="center")


def executar_consolidacao(pasta_entrada: Path, arquivo_saida: Path) -> None:
    """
    Função principal que executa toda a consolidação.

    Args:
        pasta_entrada: Pasta com os 12 arquivos .xlsx
        arquivo_saida: Caminho do arquivo de saída .xlsx
    """
    totais, linhas_invalidas, avisos = consolidar_vendas(pasta_entrada)
    ranking = gerar_ranking(totais)
    escrever_relatorio(totais, ranking, linhas_invalidas, avisos, arquivo_saida)
