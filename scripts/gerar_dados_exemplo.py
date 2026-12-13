"""Gera 12 planilhas fictícias de vendas mensais em dados_exemplo/."""

from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

MESES = [
    "janeiro",
    "fevereiro",
    "marco",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
]

PRODUTOS = [
    "Camiseta",
    "Calça",
    "Boné",
    "Tênis",
    "Meia",
    "Jaqueta",
    "Shorts",
    "Vestido",
    "Blusa",
    "Cinto",
    "Mochila",
    "Relógio",
    "Óculos",
    "Pulseira",
    "Anel",
]

SEED_BASE = 42


def _seed_para_mes(mes: str) -> int:
    """Gera seed determinístico baseado no nome do mês."""
    return SEED_BASE + sum(ord(c) for c in mes)


def gerar_planilha_mes(mes: str, caminho: Path) -> None:
    """Gera uma planilha para um mês específico com alguns erros propositais."""
    rng = random.Random(_seed_para_mes(mes))
    n_linhas = rng.randint(15, 30)
    linhas = []

    for _i in range(n_linhas):
        produto = rng.choice(PRODUTOS)
        qtd = rng.randint(1, 50)
        linhas.append({"Produto": produto, "Quantidade": qtd})

    # Adicionar alguns erros propositais
    erros = [
        {"Produto": "Camiseta ", "Quantidade": ""},  # quantidade vazia + espaço no nome
        {"Produto": "  Calça", "Quantidade": -5},  # quantidade negativa + espaços
        {"Produto": "Boné", "Quantidade": "abc"},  # quantidade texto
        {"Produto": "Tênis", "Quantidade": 0},  # quantidade zero (válido)
        {"Produto": "Meia", "Quantidade": None},  # quantidade None
    ]
    linhas.extend(rng.sample(erros, k=min(3, len(erros))))

    df = pd.DataFrame(linhas)
    df.to_excel(caminho, index=False)


def main() -> None:
    """Gera as 12 planilhas na pasta dados_exemplo/."""
    pasta = Path(__file__).parent.parent / "dados_exemplo"
    pasta.mkdir(parents=True, exist_ok=True)

    for mes in MESES:
        arquivo = pasta / f"vendas_{mes}.xlsx"
        gerar_planilha_mes(mes, arquivo)
        print(f"Gerado: {arquivo}")  # noqa: T201

    print(f"\n12 planilhas geradas em {pasta}")  # noqa: T201


if __name__ == "__main__":
    main()
