# Regras do projeto

## Contexto
- Este é um projeto de cliente. Os requisitos estão em spec.md: leia antes de começar.
- Se algo estiver ambíguo no spec.md, pergunte antes de implementar.

## Padrões de código
- Python 3.12 ou superior, dependências gerenciadas com uv.
- Tipagem em todas as funções e docstrings curtas em português.
- Formatação e lint com ruff: rodar `uv run ruff check --fix .` e `uv run ruff format .`.
- Funções pequenas, nomes claros, sem código morto e sem comentários óbvios.
- Uma funcionalidade por vez, com commit ao final de cada uma.

## Segurança
- Nunca escrever senhas, tokens ou chaves no código: usar variáveis de ambiente (.env).
- Manter .env.example atualizado e .env no .gitignore.
- Nunca usar dados reais de clientes em exemplos ou testes: usar dados fictícios.

## Testes
- Toda funcionalidade nova precisa de teste em tests/ com pytest.
- Rodar `uv run pytest` antes de considerar qualquer tarefa concluída.

## Entrega
- README atualizado com instalação, uso e exemplos.
- Commits no padrão Conventional Commits (feat:, fix:, docs:, test:, refactor:, chore:).
- Ao terminar, listar o que foi feito, o que ficou de fora e os riscos conhecidos.
