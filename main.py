import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Controle Financeiro - Vi")

# Serve os arquivos bonitos da pasta static
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Transações de exemplo, inseridas apenas na primeira criação do banco,
# para a tela não começar vazia. Depois disso valem os dados salvos.
TRANSACOES_INICIAIS = [
    ("Salário", 3500.00, "receita", "Salário", "Iago"),
    ("Aluguel", -1200.00, "despesa", "Moradia", "Severina"),
    ("Mercado", -450.00, "despesa", "Alimentação", "Pierre"),
]


def caminho_banco() -> Path:
    """Caminho do arquivo SQLite.

    Pode ser trocado pela variável de ambiente FINANCE_DB_PATH
    (útil nos testes, que usam um arquivo temporário).
    Sem a variável, o banco fica em finance.db ao lado deste arquivo.
    """
    return Path(os.environ.get("FINANCE_DB_PATH", BASE_DIR / "finance.db"))


@contextmanager
def conectar():
    """Abre a conexão, salva as alterações (commit) e fecha ao sair do `with`."""
    caminho = caminho_banco()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row  # permite acessar colunas pelo nome
    try:
        yield conexao
        conexao.commit()
    finally:
        conexao.close()


def inicializar_banco() -> None:
    """Cria a tabela se ela ainda não existir.

    As transações de exemplo só entram nessa primeira criação:
    se a pessoa apagar tudo, elas não voltam ao reiniciar o servidor.
    """
    with conectar() as conexao:
        tabela_existe = conexao.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'transacoes'"
        ).fetchone()
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS transacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL,
                tipo TEXT NOT NULL,
                categoria TEXT NOT NULL,
                usuario TEXT NOT NULL
            )
            """
        )
        if tabela_existe is None:
            conexao.executemany(
                "INSERT INTO transacoes (descricao, valor, tipo, categoria, usuario)"
                " VALUES (?, ?, ?, ?, ?)",
                TRANSACOES_INICIAIS,
            )


class Transacao(BaseModel):
    descricao: str
    valor: float
    tipo: str
    categoria: str
    usuario: str


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/transacoes")
def listar_transacoes():
    inicializar_banco()
    with conectar() as conexao:
        linhas = conexao.execute(
            "SELECT id, descricao, valor, tipo, categoria, usuario"
            " FROM transacoes ORDER BY id"
        ).fetchall()
    return [dict(linha) for linha in linhas]


@app.post("/transacoes")
def criar_transacao(t: Transacao):
    inicializar_banco()
    with conectar() as conexao:
        cursor = conexao.execute(
            "INSERT INTO transacoes (descricao, valor, tipo, categoria, usuario)"
            " VALUES (?, ?, ?, ?, ?)",
            (t.descricao, t.valor, t.tipo, t.categoria, t.usuario),
        )
        novo_id = cursor.lastrowid
    return {"id": novo_id, **t.model_dump()}


@app.get("/saldo")
def saldo():
    inicializar_banco()
    with conectar() as conexao:
        total = conexao.execute(
            "SELECT COALESCE(SUM(valor), 0) FROM transacoes"
        ).fetchone()[0]
    return {"saldo_total": float(total)}


@app.get("/resumo")
def resumo():
    inicializar_banco()
    with conectar() as conexao:
        receitas = conexao.execute(
            "SELECT COALESCE(SUM(valor), 0) FROM transacoes WHERE valor > 0"
        ).fetchone()[0]
        despesas = conexao.execute(
            "SELECT COALESCE(SUM(valor), 0) FROM transacoes WHERE valor < 0"
        ).fetchone()[0]
    receitas = float(receitas)
    despesas = float(despesas)
    return {"receitas": receitas, "despesas": despesas, "saldo": receitas + despesas}


@app.delete("/transacoes/{transacao_id}")
def deletar_transacao(transacao_id: int):
    inicializar_banco()
    with conectar() as conexao:
        conexao.execute("DELETE FROM transacoes WHERE id = ?", (transacao_id,))
    return {"ok": True}
