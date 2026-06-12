from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


def conectar():
    return sqlite3.connect("eleicao.db")


def criar_banco():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidatos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero INTEGER UNIQUE,
        nome TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS eleitores(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf TEXT UNIQUE,
        votou INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS votos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidato_id INTEGER,
        FOREIGN KEY(candidato_id)
        REFERENCES candidatos(id)
    )
    """)

    conexao.commit()
    conexao.close()


criar_banco()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/candidatos", methods=["GET", "POST"])
def candidatos():

    conexao = conectar()
    cursor = conexao.cursor()

    if request.method == "POST":

        nome = request.form["nome"]
        numero = request.form["numero"]

        try:
            cursor.execute(
                "INSERT INTO candidatos(nome, numero) VALUES (?, ?)",
                (nome, numero)
            )
            conexao.commit()
        except:
            pass

    cursor.execute(
        "SELECT id, numero, nome FROM candidatos"
    )

    lista = cursor.fetchall()

    conexao.close()

    return render_template(
        "candidatos.html",
        candidatos=lista
    )


@app.route("/eleitores", methods=["GET", "POST"])
def eleitores():

    conexao = conectar()
    cursor = conexao.cursor()

    if request.method == "POST":

        nome = request.form["nome"]
        cpf = request.form["cpf"]

        try:
            cursor.execute(
                "INSERT INTO eleitores(nome, cpf) VALUES (?, ?)",
                (nome, cpf)
            )

            conexao.commit()

        except:
            pass

    cursor.execute(
        "SELECT * FROM eleitores"
    )

    lista = cursor.fetchall()

    conexao.close()

    return render_template(
        "eleitores.html",
        eleitores=lista
    )


@app.route("/votar", methods=["GET", "POST"])
def votar():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT id, nome, numero FROM candidatos"
    )

    candidatos = cursor.fetchall()

    mensagem = ""

    if request.method == "POST":

        cpf = request.form["cpf"]
        numero = request.form["numero"]

        cursor.execute(
            "SELECT id, votou FROM eleitores WHERE cpf=?",
            (cpf,)
        )

        eleitor = cursor.fetchone()

        if eleitor:

            if eleitor[1] == 0:

                cursor.execute(
                    "SELECT id FROM candidatos WHERE numero=?",
                    (numero,)
                )

                candidato = cursor.fetchone()

                if candidato:

                    cursor.execute(
                        "INSERT INTO votos(candidato_id) VALUES(?)",
                        (candidato[0],)
                    )

                    cursor.execute(
                        "UPDATE eleitores SET votou=1 WHERE id=?",
                        (eleitor[0],)
                    )

                    conexao.commit()

                    mensagem = "Voto registrado com sucesso!"

                else:
                    mensagem = "Candidato não encontrado."

            else:
                mensagem = "Este eleitor já votou."

        else:
            mensagem = "CPF não cadastrado."

    conexao.close()

    return render_template(
        "votar.html",
        candidatos=candidatos,
        mensagem=mensagem
    )


@app.route("/resultado")
def resultado():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            c.nome,
            c.numero,
            COUNT(v.id) as total
        FROM candidatos c
        LEFT JOIN votos v
            ON c.id = v.candidato_id
        GROUP BY c.id
        ORDER BY total DESC
    """)

    resultados = cursor.fetchall()

    conexao.close()

    return render_template(
        "resultado.html",
        resultados=resultados
    )


@app.route("/excluir_candidato/<int:id>")
def excluir_candidato(id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "DELETE FROM votos WHERE candidato_id=?",
        (id,)
    )

    cursor.execute(
        "DELETE FROM candidatos WHERE id=?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/candidatos")


@app.route("/excluir_eleitor/<int:id>")
def excluir_eleitor(id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "DELETE FROM eleitores WHERE id=?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/eleitores")


if __name__ == "__main__":
    app.run(debug=True)