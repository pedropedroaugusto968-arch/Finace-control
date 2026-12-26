# Finance Control

Aplicativo desktop de controle pessoal em Python, CustomTkinter e SQLite. Não exige contas conectadas nem serviços externos.

## Executar (Windows)
Requer Python 3.10+.
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
No Linux/macOS, use `source .venv/bin/activate`. A interface oferece cadastro, edição, exclusão, filtro mensal e por tipo, resumo de receitas/despesas/saldo e exportação CSV.

Os dados ficam em `data/finance.sqlite`, criado automaticamente. Faça backup da pasta data com o aplicativo fechado. Os valores são armazenados em centavos inteiros para evitar erros de arredondamento. Os indicadores mostram todos os tipos do mês selecionado; apenas a tabela/exportação respeitam o filtro por tipo. Não é um serviço bancário, nem faz pagamentos.

## Testar a lógica
```
python -m unittest discover -s tests
```
