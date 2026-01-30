from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, send_file, session, abort
)
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user, current_user
)
import sqlite3
import os
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# =========================================================
# CONFIGURAÇÃO
# =========================================================
DB_PATH = "/tmp/fiado.db"   # funciona no Mac, Windows e Render

app = Flask(__name__)
app.secret_key = "controle_fiado_secret_2025"

# =========================================================
# LOGIN MANAGER
# =========================================================
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


class User(UserMixin):
    def __init__(self, id, nome, senha):
        self.id = id
        self.nome = nome
        self.senha = senha


@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, nome, senha FROM usuarios WHERE id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return User(*row)
    return None


# =========================================================
# BANCO DE DADOS
# =========================================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        data TEXT,
        valor_compra REAL DEFAULT 0,
        valor_pago REAL DEFAULT 0,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT UNIQUE,
        senha TEXT
    )
    """)

    # usuário padrão
    c.execute("SELECT id FROM usuarios WHERE nome='admin'")
    if not c.fetchone():
        c.execute(
            "INSERT INTO usuarios (nome, senha) VALUES (?, ?)",
            ("admin", "1234")
        )
        print("Usuário padrão criado: admin / 1234")

    conn.commit()
    conn.close()


init_db()


def db():
    return sqlite3.connect(DB_PATH)


# =========================================================
# LOGIN / LOGOUT
# =========================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")

        conn = db()
        c = conn.cursor()
        c.execute(
            "SELECT id, nome, senha FROM usuarios WHERE nome=? AND senha=?",
            (usuario, senha)
        )
        row = c.fetchone()
        conn.close()

        if row:
            login_user(User(*row))
            return redirect(url_for("index"))
        else:
            flash("Usuário ou senha inválidos")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# =========================================================
# DASHBOARD / INDEX
# =========================================================
@app.route("/")
@login_required
def index():
    conn = db()
    c = conn.cursor()

    c.execute("""
    SELECT clientes.id,
           clientes.nome,
           IFNULL(SUM(vendas.valor_compra),0),
           IFNULL(SUM(vendas.valor_pago),0),
           IFNULL(SUM(vendas.valor_compra),0) - IFNULL(SUM(vendas.valor_pago),0)
    FROM clientes
    LEFT JOIN vendas ON clientes.id = vendas.cliente_id
    GROUP BY clientes.id, clientes.nome
    ORDER BY clientes.nome
    """)
    dados = c.fetchall()

    c.execute("SELECT COUNT(*) FROM clientes")
    total_clientes = c.fetchone()[0]

    c.execute("SELECT IFNULL(SUM(valor_compra),0) FROM vendas")
    total_vendido = c.fetchone()[0]

    c.execute("SELECT IFNULL(SUM(valor_pago),0) FROM vendas")
    total_pago = c.fetchone()[0]

    total_devedor = total_vendido - total_pago
    conn.close()

    nomes = [d[1] for d in dados]
    saldos = [d[4] for d in dados]
    total_compras = [d[2] for d in dados]
    total_pagos = [d[3] for d in dados]

    return render_template(
        "index.html",
        dados=dados,
        nomes=nomes,
        saldos=saldos,
        total_compras=total_compras,
        total_pagos=total_pagos,
        total_clientes=total_clientes,
        total_vendido=total_vendido,
        total_pago=total_pago,
        total_devedor=total_devedor
    )


# =========================================================
# CLIENTES
# =========================================================
@app.route("/cliente", methods=["GET", "POST"])
@login_required
def cliente():
    if request.method == "POST":
        nome = request.form.get("nome")
        if nome:
            conn = db()
            c = conn.cursor()
            c.execute("INSERT INTO clientes (nome) VALUES (?)", (nome,))
            conn.commit()
            conn.close()
            return redirect(url_for("index"))
    return render_template("clientes.html")


@app.route("/excluir/<int:cliente_id>")
@login_required
def excluir(cliente_id):
    conn = db()
    c = conn.cursor()

    c.execute("SELECT id, nome FROM clientes WHERE id=?", (cliente_id,))
    cliente = c.fetchone()
    if not cliente:
        conn.close()
        abort(404)

    c.execute("SELECT id, cliente_id, data, valor_compra, valor_pago FROM vendas WHERE cliente_id=?", (cliente_id,))
    vendas = c.fetchall()

    session["ultima_acao"] = {
        "tipo": "excluir_cliente",
        "dados": {"id": cliente[0], "nome": cliente[1], "vendas": vendas}
    }

    c.execute("DELETE FROM vendas WHERE cliente_id=?", (cliente_id,))
    c.execute("DELETE FROM clientes WHERE id=?", (cliente_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# =========================================================
# LANÇAMENTOS E PAGAMENTOS
# =========================================================
@app.route("/lancar/<int:cliente_id>", methods=["GET", "POST"])
@login_required
def lancar(cliente_id):
    conn = db()
    c = conn.cursor()
    c.execute("SELECT nome FROM clientes WHERE id=?", (cliente_id,))
    cliente = c.fetchone()
    if not cliente:
        conn.close()
        abort(404)

    if request.method == "POST":
        data = request.form.get("data")
        valor_compra = float(request.form.get("valor_compra") or 0)
        valor_pago = float(request.form.get("valor_pago") or 0)

        c.execute(
            "INSERT INTO vendas (cliente_id, data, valor_compra, valor_pago) VALUES (?, ?, ?, ?)",
            (cliente_id, data, valor_compra, valor_pago)
        )
        venda_id = c.lastrowid
        conn.commit()
        conn.close()

        session["ultima_acao"] = {"tipo": "lancamento", "dados": {"id": venda_id}}
        return redirect(url_for("index"))

    conn.close()
    hoje = datetime.today().strftime("%Y-%m-%d")
    return render_template("lancar.html", cliente=cliente[0], cliente_id=cliente_id, data=hoje)


@app.route("/pagamento/<int:cliente_id>", methods=["POST"])
@login_required
def pagamento(cliente_id):
    valor_pago = float(request.form.get("valor_pago") or 0)
    data = datetime.today().strftime("%Y-%m-%d")

    conn = db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO vendas (cliente_id, data, valor_compra, valor_pago) VALUES (?, ?, 0, ?)",
        (cliente_id, data, valor_pago)
    )
    venda_id = c.lastrowid
    conn.commit()
    conn.close()

    session["ultima_acao"] = {"tipo": "pagamento", "dados": {"id": venda_id}}
    return redirect(url_for("index"))


# =========================================================
# HISTÓRICO
# =========================================================
@app.route("/cliente/<int:cliente_id>")
@login_required
def historico(cliente_id):
    conn = db()
    c = conn.cursor()

    c.execute("SELECT nome FROM clientes WHERE id=?", (cliente_id,))
    cliente = c.fetchone()
    if not cliente:
        conn.close()
        abort(404)

    c.execute("SELECT id, data, valor_compra, valor_pago FROM vendas WHERE cliente_id=? ORDER BY data DESC", (cliente_id,))
    vendas = c.fetchall()

    c.execute("SELECT IFNULL(SUM(valor_compra),0), IFNULL(SUM(valor_pago),0) FROM vendas WHERE cliente_id=?", (cliente_id,))
    total_compra, total_pago = c.fetchone()
    saldo = total_compra - total_pago

    conn.close()
    return render_template(
        "historico.html",
        cliente=cliente[0],
        cliente_id=cliente_id,
        vendas=vendas,
        total_compra=total_compra,
        total_pago=total_pago,
        saldo=saldo
    )


# =========================================================
# DESFAZER ÚLTIMA AÇÃO
# =========================================================
@app.route("/desfazer", methods=["POST"])
@login_required
def desfazer():
    acao = session.get("ultima_acao")
    if not acao:
        return redirect(url_for("index"))

    conn = db()
    c = conn.cursor()

    if acao["tipo"] == "excluir_cliente":
        d = acao["dados"]
        c.execute("INSERT INTO clientes (id, nome) VALUES (?, ?)", (d["id"], d["nome"]))
        for v in d["vendas"]:
            c.execute(
                "INSERT INTO vendas (id, cliente_id, data, valor_compra, valor_pago) VALUES (?, ?, ?, ?, ?)",
                v
            )

    elif acao["tipo"] in ("pagamento", "lancamento"):
        c.execute("DELETE FROM vendas WHERE id=?", (acao["dados"]["id"],))

    conn.commit()
    conn.close()
    session.pop("ultima_acao", None)
    return redirect(url_for("index"))


# =========================================================
# PDF
# =========================================================
@app.route("/baixar/<int:cliente_id>")
@login_required
def baixar(cliente_id):
    conn = db()
    c = conn.cursor()

    c.execute("SELECT nome FROM clientes WHERE id=?", (cliente_id,))
    cliente = c.fetchone()
    if not cliente:
        conn.close()
        abort(404)

    c.execute("SELECT data, valor_compra, valor_pago FROM vendas WHERE cliente_id=? ORDER BY data", (cliente_id,))
    vendas = c.fetchall()
    conn.close()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, 820, f"Resumo de {cliente[0]}")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 800, datetime.now().strftime("%d/%m/%Y %H:%M"))

    y = 770
    total_c = total_p = 0
    for d, c_, p_ in vendas:
        pdf.drawString(50, y, f"{d} - Compra: R$ {c_:.2f} | Pago: R$ {p_:.2f}")
        y -= 14
        total_c += c_
        total_p += p_

    pdf.drawString(50, y-20, f"Total Compras: R$ {total_c:.2f}")
    pdf.drawString(50, y-35, f"Total Pago: R$ {total_p:.2f}")
    pdf.drawString(50, y-50, f"Saldo: R$ {total_c-total_p:.2f}")

    pdf.showPage()
    pdf.save()
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name=f"Resumo_{cliente[0]}.pdf")


# =========================================================
# BACKUP
# =========================================================
@app.route("/backup")
@login_required
def backup():
    if os.path.exists(DB_PATH):
        return send_file(DB_PATH, as_attachment=True)
    return redirect(url_for("index"))


# =========================================================
# ERRO 404
# =========================================================
@app.errorhandler(404)
def erro_404(e):
    return render_template("404.html"), 404


# =========================================================
# START
# =========================================================
if __name__ == "__main__":
    app.run(debug=True)
