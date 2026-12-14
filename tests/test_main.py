"""Testes da API usando um banco SQLite temporário por teste.

A variável FINANCE_DB_PATH aponta para um arquivo dentro de tmp_path,
então os testes nunca mexem no finance.db real do projeto.
"""

import importlib

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture()
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("FINANCE_DB_PATH", str(tmp_path / "teste.db"))
    return TestClient(main.app)


def test_listar_transacoes_iniciais(cliente):
    resposta = cliente.get("/transacoes")

    assert resposta.status_code == 200
    transacoes = resposta.json()
    assert len(transacoes) == 3
    assert transacoes[0] == {
        "id": 1,
        "descricao": "Salário",
        "valor": 3500.00,
        "tipo": "receita",
        "categoria": "Salário",
        "usuario": "Iago",
    }


def test_criar_transacao(cliente):
    nova = {
        "descricao": "Freelance",
        "valor": 800.00,
        "tipo": "receita",
        "categoria": "Trabalho",
        "usuario": "Vitória Santos",
    }

    resposta = cliente.post("/transacoes", json=nova)

    assert resposta.status_code == 200
    criada = resposta.json()
    assert criada == {"id": 4, **nova}

    descricoes = [t["descricao"] for t in cliente.get("/transacoes").json()]
    assert "Freelance" in descricoes


def test_excluir_transacao(cliente):
    resposta = cliente.delete("/transacoes/2")

    assert resposta.status_code == 200
    assert resposta.json() == {"ok": True}
    ids = [t["id"] for t in cliente.get("/transacoes").json()]
    assert ids == [1, 3]


def test_saldo(cliente):
    resposta = cliente.get("/saldo")

    assert resposta.status_code == 200
    # 3500 - 1200 - 450
    assert resposta.json() == {"saldo_total": 1850.00}


def test_resumo(cliente):
    resposta = cliente.get("/resumo")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "receitas": 3500.00,
        "despesas": -1650.00,
        "saldo": 1850.00,
    }


def test_saldo_e_resumo_apos_criar_e_excluir(cliente):
    cliente.post(
        "/transacoes",
        json={
            "descricao": "Conta de luz",
            "valor": -150.00,
            "tipo": "despesa",
            "categoria": "Moradia",
            "usuario": "Vitória Santos",
        },
    )
    assert cliente.get("/saldo").json() == {"saldo_total": 1700.00}
    assert cliente.get("/resumo").json()["despesas"] == -1800.00

    cliente.delete("/transacoes/1")  # remove o salário de 3500
    assert cliente.get("/saldo").json() == {"saldo_total": -1800.00}
    assert cliente.get("/resumo").json() == {
        "receitas": 0.00,
        "despesas": -1800.00,
        "saldo": -1800.00,
    }


def test_persistencia_ao_reiniciar_app(tmp_path, monkeypatch):
    caminho_banco = tmp_path / "persistencia.db"
    monkeypatch.setenv("FINANCE_DB_PATH", str(caminho_banco))

    cliente = TestClient(main.app)
    cliente.post(
        "/transacoes",
        json={
            "descricao": "Venda",
            "valor": 250.00,
            "tipo": "receita",
            "categoria": "Vendas",
            "usuario": "Vitória Santos",
        },
    )
    cliente.delete("/transacoes/3")  # apaga o Mercado
    assert caminho_banco.exists()

    # Simula parar e subir o servidor de novo: recarrega o módulo
    # e cria um cliente novo, usando o mesmo arquivo de banco.
    importlib.reload(main)
    cliente_novo = TestClient(main.app)

    descricoes = [t["descricao"] for t in cliente_novo.get("/transacoes").json()]
    assert "Venda" in descricoes
    assert "Mercado" not in descricoes
    assert cliente_novo.get("/saldo").json() == {"saldo_total": 2550.00}
