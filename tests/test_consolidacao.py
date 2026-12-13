"""Testes para o módulo de consolidação."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd
import pytest

from automacao.consolidacao import (
    LinhaInvalida,
    consolidar_vendas,
    escrever_relatorio,
    executar_consolidacao,
    gerar_ranking,
    ler_planilha,
    normalizar_nome_produto,
    validar_quantidade,
)


def _criar_pasta_com_planilhas(planilhas: list[list[dict]]) -> Path:
    """Cria pasta temporária com planilhas para testes."""
    pasta = Path(tempfile.mkdtemp())
    for i, dados in enumerate(planilhas):
        df = pd.DataFrame(dados)
        df.to_excel(pasta / f"vendas_{i}.xlsx", index=False)
    return pasta


class TestNormalizarNomeProduto:
    def test_remove_espacos_pontas(self) -> None:
        assert normalizar_nome_produto("  Camiseta  ") == "camiseta"

    def test_ignora_maiusculas_minusculas(self) -> None:
        assert normalizar_nome_produto("CAMISETA") == "camiseta"
        assert normalizar_nome_produto("camiseta") == "camiseta"
        assert normalizar_nome_produto("Camiseta") == "camiseta"

    def test_mantem_espacos_internos(self) -> None:
        assert normalizar_nome_produto("Camiseta Branca") == "camiseta branca"


class TestValidarQuantidade:
    def test_valida_inteiro_positivo(self) -> None:
        ok, qtd, msg = validar_quantidade(10)
        assert ok is True
        assert qtd == 10
        assert msg == ""

    def test_valida_zero(self) -> None:
        ok, qtd, _msg = validar_quantidade(0)
        assert ok is True
        assert qtd == 0

    def test_valida_string_numerica(self) -> None:
        ok, qtd, _msg = validar_quantidade("25")
        assert ok is True
        assert qtd == 25

    def test_rejeita_vazio(self) -> None:
        ok, qtd, msg = validar_quantidade("")
        assert ok is False
        assert qtd is None
        assert "vazia" in msg.lower()

    def test_rejeita_none(self) -> None:
        ok, qtd, msg = validar_quantidade(None)
        assert ok is False
        assert qtd is None
        assert "vazia" in msg.lower()

    def test_rejeita_negativo(self) -> None:
        ok, qtd, msg = validar_quantidade(-3)
        assert ok is False
        assert qtd is None
        assert "negativa" in msg.lower()

    def test_rejeita_texto(self) -> None:
        ok, qtd, msg = validar_quantidade("abc")
        assert ok is False
        assert qtd is None
        assert "numérica" in msg.lower()

    def test_rejeita_float(self) -> None:
        ok, qtd, _msg = validar_quantidade(3.14)
        assert ok is False
        assert qtd is None

    def test_aceita_float_como_string_inteiro(self) -> None:
        ok, qtd, _msg = validar_quantidade("10.0")
        assert ok is True
        assert qtd == 10

    def test_aceita_float_inteiro(self) -> None:
        ok, qtd, _msg = validar_quantidade(10.0)
        assert ok is True
        assert qtd == 10

    def test_rejeita_float_nao_inteiro_como_string(self) -> None:
        ok, qtd, _msg = validar_quantidade("3.14")
        assert ok is False
        assert qtd is None


class TestLerPlanilha:
    def _criar_planilha_temp(self, dados: list[dict]) -> Path:
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
            df = pd.DataFrame(dados)
            df.to_excel(f.name, index=False)
            return Path(f.name)

    def test_le_dados_validos(self) -> None:
        caminho = self._criar_planilha_temp(
            [
                {"Produto": "Camiseta", "Quantidade": 10},
                {"Produto": "Calça", "Quantidade": 4},
            ]
        )
        dados, invalidos = ler_planilha(caminho)
        assert dados == [("camiseta", "Camiseta", 10), ("calça", "Calça", 4)]
        assert invalidos == []
        caminho.unlink()

    def test_normaliza_nomes_produto(self) -> None:
        caminho = self._criar_planilha_temp(
            [
                {"Produto": "  Camiseta  ", "Quantidade": 5},
                {"Produto": "CAMISETA", "Quantidade": 3},
            ]
        )
        dados, _ = ler_planilha(caminho)
        assert dados == [("camiseta", "Camiseta", 5), ("camiseta", "CAMISETA", 3)]
        caminho.unlink()

    def test_registra_linhas_invalidas(self) -> None:
        caminho = self._criar_planilha_temp(
            [
                {"Produto": "Camiseta", "Quantidade": 10},
                {"Produto": "Calça", "Quantidade": ""},
                {"Produto": "Boné", "Quantidade": -2},
                {"Produto": "Tênis", "Quantidade": "abc"},
            ]
        )
        dados, invalidos = ler_planilha(caminho)
        assert len(dados) == 1
        assert len(invalidos) == 3
        motivos = [inv.motivo for inv in invalidos]
        assert any("vazia" in m.lower() for m in motivos)
        assert any("negativa" in m.lower() for m in motivos)
        assert any("numérica" in m.lower() for m in motivos)
        caminho.unlink()

    def test_erro_coluna_faltando(self) -> None:
        caminho = self._criar_planilha_temp(
            [
                {"Produto": "Camiseta", "Qtd": 10},
            ]
        )
        with pytest.raises(ValueError, match="colunas obrigatórias ausentes"):
            ler_planilha(caminho)
        caminho.unlink()

    def test_rejeita_produto_vazio_ou_nan(self) -> None:
        caminho = self._criar_planilha_temp(
            [
                {"Produto": "Camiseta", "Quantidade": 10},
                {"Produto": "", "Quantidade": 5},
                {"Produto": None, "Quantidade": 3},
                {"Produto": float("nan"), "Quantidade": 2},
            ]
        )
        dados, invalidos = ler_planilha(caminho)
        assert len(dados) == 1
        assert len(invalidos) == 3
        for inv in invalidos:
            assert inv.motivo == "Produto vazio"
        caminho.unlink()


class TestConsolidarVendas:
    def _criar_pasta_com_planilhas(self, planilhas: list[list[dict]]) -> Path:
        pasta = Path(tempfile.mkdtemp())
        for i, dados in enumerate(planilhas):
            df = pd.DataFrame(dados)
            df.to_excel(pasta / f"vendas_{i}.xlsx", index=False)
        return pasta

    def test_soma_quantidades_mesmo_produto(self) -> None:
        pasta = self._criar_pasta_com_planilhas(
            [
                [{"Produto": "Camiseta", "Quantidade": 10}],
                [{"Produto": "Camiseta", "Quantidade": 7}],
            ]
        )
        totais, invalidos, _avisos = consolidar_vendas(pasta)
        assert totais["camiseta"] == ("Camiseta", 17)
        assert invalidos == []
        # limpar
        for f in pasta.glob("*.xlsx"):
            f.unlink()
        pasta.rmdir()

    def test_agrupa_produtos_diferentes(self) -> None:
        pasta = self._criar_pasta_com_planilhas(
            [
                [{"Produto": "Camiseta", "Quantidade": 10}, {"Produto": "Calça", "Quantidade": 4}],
                [{"Produto": "Boné", "Quantidade": 12}],
            ]
        )
        totais, _, _ = consolidar_vendas(pasta)
        assert totais["camiseta"] == ("Camiseta", 10)
        assert totais["calça"] == ("Calça", 4)
        assert totais["boné"] == ("Boné", 12)
        for f in pasta.glob("*.xlsx"):
            f.unlink()
        pasta.rmdir()

    def test_avisa_quando_nao_tem_12_arquivos(self) -> None:
        pasta = self._criar_pasta_com_planilhas(
            [
                [{"Produto": "Camiseta", "Quantidade": 10}],
            ]
        )
        _, _, avisos = consolidar_vendas(pasta)
        assert any("12 arquivos" in a for a in avisos)
        for f in pasta.glob("*.xlsx"):
            f.unlink()
        pasta.rmdir()

    def test_acumula_linhas_invalidas_de_todos_arquivos(self) -> None:
        pasta = self._criar_pasta_com_planilhas(
            [
                [{"Produto": "Camiseta", "Quantidade": ""}],
                [{"Produto": "Calça", "Quantidade": -1}],
            ]
        )
        _, invalidos, _ = consolidar_vendas(pasta)
        assert len(invalidos) == 2
        for f in pasta.glob("*.xlsx"):
            f.unlink()
        pasta.rmdir()


class TestGerarRanking:
    def test_ordem_decrescente_quantidade(self) -> None:
        totais = {"camiseta": ("Camiseta", 17), "boné": ("Boné", 12), "calça": ("Calça", 4)}
        ranking = gerar_ranking(totais)
        assert ranking == [
            (1, "Camiseta", 17),
            (2, "Boné", 12),
            (3, "Calça", 4),
        ]

    def test_limite_top_10(self) -> None:
        totais = {f"prod{i}": (f"Prod{i}", 100 - i) for i in range(15)}
        ranking = gerar_ranking(totais, limite=10)
        assert len(ranking) == 10
        assert ranking[0][0] == 1
        assert ranking[-1][0] == 10

    def test_empate_ordem_alfabetica(self) -> None:
        totais = {"camiseta": ("Camiseta", 10), "boné": ("Boné", 10), "calça": ("Calça", 5)}
        ranking = gerar_ranking(totais)
        # boné vem antes de camiseta alfabeticamente (pelo nome normalizado)
        assert ranking[0] == (1, "Boné", 10)
        assert ranking[1] == (2, "Camiseta", 10)
        assert ranking[2] == (3, "Calça", 5)

    def test_menos_de_10_produtos(self) -> None:
        totais = {"camiseta": ("Camiseta", 10), "calça": ("Calça", 5)}
        ranking = gerar_ranking(totais)
        assert len(ranking) == 2


class TestEscreverRelatorio:
    def test_cria_arquivo_com_abas_corretas(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
            saida = Path(f.name)

        totais = {"camiseta": ("Camiseta", 17), "boné": ("Boné", 12), "calça": ("Calça", 4)}
        ranking = [(1, "Camiseta", 17), (2, "Boné", 12), (3, "Calça", 4)]
        escrever_relatorio(totais, ranking, [], [], saida)

        xl = pd.ExcelFile(saida)
        assert "Totais" in xl.sheet_names
        assert "Top 10" in xl.sheet_names
        assert "Alertas" not in xl.sheet_names

        df_totais = pd.read_excel(saida, sheet_name="Totais")
        assert list(df_totais.columns) == ["Produto", "Quantidade total"]
        assert len(df_totais) == 3

        df_ranking = pd.read_excel(saida, sheet_name="Top 10")
        assert list(df_ranking.columns) == ["Posição", "Produto", "Quantidade total"]
        assert len(df_ranking) == 3

        saida.unlink()

    def test_inclui_aba_alertas_quando_houve_problemas(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
            saida = Path(f.name)

        linhas_invalidas = [
            LinhaInvalida("vendas_jan.xlsx", 3, "Camiseta", "", "Quantidade vazia"),
        ]
        avisos = ["Arquivo vendas_fev.xlsx não encontrado"]

        totais = {"camiseta": ("Camiseta", 10)}
        ranking = [(1, "Camiseta", 10)]
        escrever_relatorio(totais, ranking, linhas_invalidas, avisos, saida)

        xl = pd.ExcelFile(saida)
        assert "Alertas" in xl.sheet_names

        df_alertas = pd.read_excel(saida, sheet_name="Alertas")
        assert len(df_alertas) == 2  # 1 aviso geral + 1 linha inválida
        saida.unlink()


class TestConsolidarVendasExtra:
    """Testes adicionais para consolidação."""

    def test_avisa_e_processa_13_arquivos(self) -> None:
        """Deve avisar sobre 13 arquivos mas processar todos."""
        pasta = _criar_pasta_com_planilhas(
            [[{"Produto": "Prod", "Quantidade": 1}] for _ in range(13)]
        )
        totais, _, avisos = consolidar_vendas(pasta)
        assert any("12 arquivos" in a for a in avisos)
        assert totais["prod"] == ("Prod", 13)
        for f in pasta.glob("*.xlsx"):
            f.unlink()
        pasta.rmdir()

    def test_nome_original_preservado_na_saida(self) -> None:
        """Nome original (primeira ocorrência) deve ser preservado no consolidado."""
        pasta = _criar_pasta_com_planilhas(
            [
                [{"Produto": "CAMISETA", "Quantidade": 10}],  # primeira ocorrência
                [{"Produto": "camiseta", "Quantidade": 5}],  # mesma normalizada
            ]
        )
        totais, _, _ = consolidar_vendas(pasta)
        # Deve usar o nome da primeira ocorrência
        assert totais["camiseta"] == ("CAMISETA", 15)
        for f in pasta.glob("*.xlsx"):
            f.unlink()
        pasta.rmdir()

    def test_desempate_com_nomes_caixas_diferentes(self) -> None:
        """Desempate deve usar nome normalizado, mas exibir original."""
        totais = {
            "produto_a": ("Produto A", 10),
            "produto_b": ("Produto B", 10),
        }
        ranking = gerar_ranking(totais)
        # produto_a vem antes de produto_b alfabeticamente (normalizado)
        assert ranking[0] == (1, "Produto A", 10)
        assert ranking[1] == (2, "Produto B", 10)


class TestExecutarConsolidacaoE2E:
    """Teste ponta a ponta da função principal."""

    def test_executar_consolidacao_gera_relatorio_valido(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            pasta = Path(tmpdir) / "entrada"
            pasta.mkdir()
            saida = Path(tmpdir) / "saida.xlsx"

            # Criar 12 arquivos mínimos
            for i in range(12):
                df = pd.DataFrame([{"Produto": "Teste", "Quantidade": 1}])
                df.to_excel(pasta / f"vendas_{i}.xlsx", index=False)

            executar_consolidacao(pasta, saida)

            assert saida.exists()
            xl = pd.ExcelFile(saida)
            assert "Totais" in xl.sheet_names
            assert "Top 10" in xl.sheet_names

            df_totais = pd.read_excel(saida, sheet_name="Totais")
            assert len(df_totais) == 1
            assert df_totais.iloc[0]["Produto"] == "Teste"
            assert df_totais.iloc[0]["Quantidade total"] == 12
