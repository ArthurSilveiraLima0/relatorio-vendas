"""Interface de linha de comando para consolidação de vendas."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .consolidacao import executar_consolidacao


def criar_parser() -> argparse.ArgumentParser:
    """Cria o parser de argumentos da CLI."""
    parser = argparse.ArgumentParser(
        prog="automacao",
        description="Consolida 12 planilhas mensais de vendas em um relatório único.",
    )
    parser.add_argument(
        "--pasta",
        type=Path,
        required=True,
        help="Pasta contendo os 12 arquivos .xlsx mensais",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        required=True,
        help="Arquivo de saída .xlsx (ex: relatorio.xlsx)",
    )
    return parser


def main(args: list[str] | None = None) -> int:
    """Ponto de entrada da CLI."""
    parser = criar_parser()
    parsed = parser.parse_args(args)

    pasta = parsed.pasta
    saida = parsed.saida

    if not pasta.exists():
        print(f"Erro: pasta '{pasta}' não existe", file=sys.stderr)  # noqa: T201
        return 1
    if not pasta.is_dir():
        print(f"Erro: '{pasta}' não é um diretório", file=sys.stderr)  # noqa: T201
        return 1

    if saida.suffix.lower() != ".xlsx":
        msg = f"Erro: arquivo de saída deve ter extensão .xlsx (recebido: {saida.suffix})"
        print(msg, file=sys.stderr)  # noqa: T201
        return 1

    if not saida.parent.exists():
        print(f"Erro: pasta de destino '{saida.parent}' não existe", file=sys.stderr)  # noqa: T201
        return 1

    try:
        executar_consolidacao(pasta, saida)
        print(f"Relatório gerado com sucesso: {saida}")  # noqa: T201
        return 0
    except Exception as e:
        print(f"Erro durante a consolidação: {e}", file=sys.stderr)  # noqa: T201
        return 1


if __name__ == "__main__":
    sys.exit(main())
