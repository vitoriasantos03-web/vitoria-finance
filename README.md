# Vitória Finance

Aplicação web full stack de controle financeiro pessoal, feita com FastAPI no back-end e HTML, CSS e JavaScript no front-end. Permite registrar receitas e despesas, acompanhar saldo, receitas e despesas em tempo real e exportar as transações em CSV.

## Funcionalidades

- Cadastro de receitas e despesas com categoria e responsável
- Listagem com busca e filtros por tipo
- Exclusão de transações
- Saldo total, total de receitas e total de despesas calculados pela API
- Gráfico de distribuição entre receitas e despesas
- Exportação das transações em CSV
- Interface responsiva para desktop e celular
- Persistência em banco de dados SQLite: os dados continuam salvos ao reiniciar o servidor

## Tecnologias

- Python e FastAPI (API REST)
- SQLite (banco de dados, usando o módulo `sqlite3` da biblioteca padrão do Python)
- HTML, CSS e JavaScript
- Pytest e TestClient do FastAPI (testes automatizados)

## Banco de dados

As transações são salvas em um arquivo SQLite chamado `finance.db`, criado automaticamente ao lado do `main.py` na primeira vez que a API é usada. Nessa primeira criação, três transações de exemplo (Salário, Aluguel e Mercado) são inseridas para a tela não começar vazia; depois disso, valem apenas os dados salvos — apagar tudo não traz os exemplos de volta.

O arquivo `finance.db` não é versionado no Git (está no `.gitignore`). Para recomeçar do zero, basta apagar o arquivo e subir o servidor de novo.

Para usar outro caminho de banco, defina a variável de ambiente `FINANCE_DB_PATH`:

```bash
FINANCE_DB_PATH=/caminho/para/meu-banco.db uvicorn main:app --reload
```

## Como rodar

```bash
git clone https://github.com/vitoriasantos03-web/vitoria-finance.git
cd vitoria-finance
pip install -r requirements.txt
uvicorn main:app --reload
```

Depois abra http://127.0.0.1:8000 no navegador. A documentação automática da API fica em http://127.0.0.1:8000/docs.

## Endpoints da API

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/` | Página inicial (front-end) |
| GET | `/transacoes` | Lista todas as transações |
| POST | `/transacoes` | Cria uma transação (`descricao`, `valor`, `tipo`, `categoria`, `usuario`) |
| DELETE | `/transacoes/{id}` | Exclui a transação pelo id |
| GET | `/saldo` | Retorna o saldo total |
| GET | `/resumo` | Retorna total de receitas, total de despesas e saldo |

## Como testar

Os testes usam um banco SQLite temporário (via `FINANCE_DB_PATH`), então não alteram o `finance.db` real:

```bash
pip install -r requirements.txt
pytest -v
```

Os testes cobrem listagem, criação, exclusão, saldo, resumo e a persistência dos dados ao reiniciar o app usando o mesmo arquivo de banco.
