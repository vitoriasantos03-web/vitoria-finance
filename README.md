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

## Tecnologias

- Python e FastAPI (API REST)
- HTML, CSS e JavaScript

> Observação: nesta versão os dados ficam em memória e são reiniciados quando o servidor para. A próxima evolução planejada é persistir em banco de dados.

## Como rodar

```bash
git clone https://github.com/vitoriasantos03-web/vitoria-finance.git
cd vitoria-finance
pip install -r requirements.txt
uvicorn main:app --reload
```

Depois abra http://127.0.0.1:8000 no navegador. A documentação automática da API fica em http://127.0.0.1:8000/docs.
