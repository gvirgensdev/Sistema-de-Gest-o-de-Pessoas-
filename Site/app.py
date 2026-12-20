from flask import Flask, render_template, request, redirect, session, send_from_directory
import sqlite3
from flask_bcrypt import Bcrypt
from datetime import date, timedelta, datetime
import os
from uuid import uuid4
from werkzeug.utils import secure_filename
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from io import BytesIO
from flask import send_file
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect


app = Flask(__name__)

load_dotenv()

app.secret_key = os.environ["SECRET_KEY"]

bcrypt = Bcrypt(app)
csrf = CSRFProtect(app)

BANCO_DADOS = os.path.join(app.root_path, "banco.db")

app.config["UPLOAD_FOLDER"] = os.path.join(
    app.root_path, "uploads"
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

EXTENSOES_PERMITIDAS = {"pdf", "jpg", "jpeg", "png"}


def criar_banco():

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        senha TEXT NOT NULL
    )   
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS funcionarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf TEXT,
        cargo TEXT,
        departamento TEXT,
        data_admissao TEXT,
        telefone TEXT,
        email TEXT
    )
    """)

    cursor.execute("""
CREATE TABLE IF NOT EXISTS departamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    descricao TEXT
)
""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cargos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL UNIQUE COLLATE NOCASE
    )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ferias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            funcionario_id INTEGER NOT NULL,
            data_inicio TEXT NOT NULL,
            data_fim TEXT NOT NULL,
            quantidade_dias INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Programadas',
            observacoes TEXT,
            FOREIGN KEY (funcionario_id)
                REFERENCES funcionarios(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS atividades (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            acao TEXT NOT NULL,

            descricao TEXT NOT NULL,

            usuario TEXT NOT NULL,

            data_hora TEXT NOT NULL

        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            funcionario_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            nome_arquivo TEXT NOT NULL,
            caminho TEXT NOT NULL,
            data_envio TEXT NOT NULL,
            FOREIGN KEY (funcionario_id)
                REFERENCES funcionarios(id)
        )
    """)

    conexao.commit()
    conexao.close()


def registrar_atividade(cursor, acao, descricao):

    usuario = str(session.get("usuario", "Sistema"))

    data_hora = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        INSERT INTO atividades (
            acao,
            descricao,
            usuario,
            data_hora
        )
        VALUES (?, ?, ?, ?)
    """, (acao, descricao, usuario, data_hora))
    

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        senha = request.form["senha"]


        conexao = sqlite3.connect(BANCO_DADOS)
        cursor = conexao.cursor()


        cursor.execute(
            "SELECT * FROM usuarios WHERE email=?",
            (email,)
        )


        usuario = cursor.fetchone()

        conexao.close()


        if usuario and bcrypt.check_password_hash(usuario[2], senha):

            session["usuario"] = email

            return redirect("/dashboard")


        else:

            return "Email ou senha incorretos"


    return render_template("login.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/")

@app.route("/dashboard")
def dashboard():

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    hoje = date.today().isoformat()


    # Total de funcionários

    cursor.execute(
        "SELECT COUNT(*) FROM funcionarios"
    )

    total_funcionarios = cursor.fetchone()[0]


    # Total de departamentos

    cursor.execute(
        "SELECT COUNT(*) FROM departamentos"
    )

    total_departamentos = cursor.fetchone()[0]


    # Funcionários em férias

    cursor.execute("""
        SELECT COUNT(DISTINCT funcionario_id)
        FROM ferias
        WHERE data_inicio <= ?
        AND data_fim >= ?
        AND status != 'Canceladas'
    """, (hoje, hoje))

    total_em_ferias = cursor.fetchone()[0]


    # Férias programadas

    cursor.execute("""
        SELECT COUNT(*)
        FROM ferias
        WHERE data_inicio > ?
        AND status != 'Canceladas'
    """, (hoje,))

    total_ferias_programadas = cursor.fetchone()[0]

    

    cursor.execute("""
        SELECT departamento, COUNT(*)
        FROM funcionarios
        GROUP BY departamento
        ORDER BY departamento
    """)

    dados_departamentos = cursor.fetchall()

    nomes_departamentos = [
        item[0] or "Sem departamento"
        for item in dados_departamentos
    ]

    quantidade_funcionarios = [
        item[1]
        for item in dados_departamentos
    ]

        # Próximas férias - próximos 30 dias

    limite = (date.today() + timedelta(days=30)).isoformat()

    cursor.execute("""
        SELECT
            funcionarios.nome,
            funcionarios.departamento,
            ferias.data_inicio,
            ferias.data_fim,
            ferias.quantidade_dias

        FROM ferias

        INNER JOIN funcionarios
            ON ferias.funcionario_id = funcionarios.id

        WHERE ferias.data_inicio > ?
        AND ferias.data_inicio <= ?
        AND ferias.status != 'Canceladas'

        ORDER BY ferias.data_inicio ASC

    """, (hoje, limite))

    proximas_ferias = cursor.fetchall()

    limite_alertas = (
        date.today() + timedelta(days=7)
    ).isoformat()

    inicio_admissoes = (
        date.today() - timedelta(days=30)
    ).isoformat()


    # Férias próximas

    cursor.execute("""
        SELECT COUNT(*)
        FROM ferias
        WHERE data_inicio > ?
        AND data_inicio <= ?
        AND status != 'Canceladas'
    """, (hoje, limite_alertas))

    alerta_proximas_ferias = cursor.fetchone()[0]


    # Término de férias

    cursor.execute("""
        SELECT COUNT(DISTINCT funcionario_id)
        FROM ferias
        WHERE data_inicio <= ?
        AND data_fim >= ?
        AND data_fim <= ?
        AND status != 'Canceladas'
    """, (hoje, hoje, limite_alertas))

    alerta_retorno_ferias = cursor.fetchone()[0]


    # Admissões recentes

    cursor.execute("""
        SELECT COUNT(*)
        FROM funcionarios
        WHERE data_admissao >= ?
        AND data_admissao <= ?
    """, (inicio_admissoes, hoje))

    alerta_admissoes = cursor.fetchone()[0]
    conexao.close()


    return render_template(
         "dashboard.html",
        total_funcionarios=total_funcionarios,
        total_departamentos=total_departamentos,
        total_em_ferias=total_em_ferias,
        total_ferias_programadas=total_ferias_programadas,
        nomes_departamentos=nomes_departamentos,
        quantidade_funcionarios=quantidade_funcionarios,
        proximas_ferias=proximas_ferias,
        alerta_proximas_ferias=alerta_proximas_ferias,
        alerta_retorno_ferias=alerta_retorno_ferias,
        alerta_admissoes=alerta_admissoes
    )

@app.route("/funcionarios")
def funcionarios():


    if "usuario" not in session:

        return redirect("/")

    
    conexao = sqlite3.connect(BANCO_DADOS)

    cursor = conexao.cursor()


    cursor.execute(
        "SELECT * FROM funcionarios"
    )


    funcionarios = cursor.fetchall()


    conexao.close()


    return render_template(
        "funcionarios.html",
        funcionarios=funcionarios
    )

@app.route("/excluir_funcionario/<int:id>", methods=["POST"])
def excluir_funcionario(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    # Buscar funcionário antes da exclusão

    cursor.execute(
        "SELECT nome, departamento FROM funcionarios WHERE id = ?",
        (id,)
    )

    funcionario = cursor.fetchone()

    if funcionario is None:

        conexao.close()

        return redirect("/funcionarios")


    # Verificar se possui registros de férias

    cursor.execute(
        "SELECT id FROM ferias WHERE funcionario_id = ?",
        (id,)
    )

    if cursor.fetchone():

        conexao.close()

        return "Este funcionário possui registros de férias vinculados.", 400


    # Excluir funcionário

    cursor.execute(
        "DELETE FROM funcionarios WHERE id = ?",
        (id,)
    )


    # Registrar atividade

    registrar_atividade(
        cursor,
        "Funcionário excluído",
        f"{funcionario[0]} - {funcionario[1]}"
    )

    conexao.commit()

    conexao.close()

    return redirect("/funcionarios")



@app.route("/novo_funcionario", methods=["GET", "POST"])
def novo_funcionario():

    if "usuario" not in session:
        return redirect("/")

    if request.method == "POST":

        nome = request.form["nome"]
        cpf = request.form["cpf"]
        cargo = request.form["cargo"].strip()
        departamento = request.form["departamento"].strip()
        data_admissao = request.form["data_admissao"]
        telefone = request.form["telefone"]
        email = request.form["email"]

        if cargo == "novo":
            cargo = request.form["novo_cargo"].strip()

        if departamento == "novo":
            departamento = request.form["novo_departamento"].strip()

        if not cargo or not departamento:
            return "Informe o cargo e o departamento", 400

        conexao = sqlite3.connect(BANCO_DADOS)
        cursor = conexao.cursor()

        cursor.execute(
            "INSERT OR IGNORE INTO cargos (nome) VALUES (?)",
            (cargo,)
        )

        cursor.execute(
            "SELECT id FROM departamentos WHERE nome = ? COLLATE NOCASE",
            (departamento,)
        )

        departamento_existente = cursor.fetchone()

        if departamento_existente is None:

            cursor.execute(
                "INSERT INTO departamentos (nome, descricao) VALUES (?, ?)",
                (departamento, "")
            )

        cursor.execute(
            """
            INSERT INTO funcionarios
            (
                nome,
                cpf,
                cargo,
                departamento,
                data_admissao,
                telefone,
                email
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nome,
                cpf,
                cargo,
                departamento,
                data_admissao,
                telefone,
                email
            )
        )

        registrar_atividade(
            cursor,
            "Funcionário cadastrado",
            f"{nome} - {departamento}"
        )

        conexao.commit()
        conexao.close()

        return redirect("/funcionarios")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM cargos ORDER BY nome")
    cargos = cursor.fetchall()

    cursor.execute("SELECT * FROM departamentos ORDER BY nome")
    departamentos = cursor.fetchall()

    conexao.close()

    return render_template(
        "novo_funcionario.html",
        cargos=cargos,
        departamentos=departamentos
    )
@app.route("/editar_funcionario/<int:id>", methods=["GET", "POST"])
def editar_funcionario(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    if request.method == "POST":

        nome = request.form["nome"]
        cpf = request.form["cpf"]
        cargo = request.form["cargo"].strip()
        departamento = request.form["departamento"].strip()

        if cargo == "novo":
            cargo = request.form["novo_cargo"].strip()

        if departamento == "novo":
            departamento = request.form["novo_departamento"].strip()

        if not cargo or not departamento:
            conexao.close()
            return "Informe o cargo e o departamento", 400

        cursor.execute(
            "INSERT OR IGNORE INTO cargos (nome) VALUES (?)",
            (cargo,)
        )

        cursor.execute(
            "SELECT id FROM departamentos WHERE nome = ? COLLATE NOCASE",
            (departamento,)
        )

        if cursor.fetchone() is None:

            cursor.execute(
                "INSERT INTO departamentos (nome, descricao) VALUES (?, ?)",
                (departamento, "")
            )
        data_admissao = request.form["data_admissao"]
        telefone = request.form["telefone"]
        email = request.form["email"]


        cursor.execute(
            """
            UPDATE funcionarios SET

            nome=?,
            cpf=?,
            cargo=?,
            departamento=?,
            data_admissao=?,
            telefone=?,
            email=?

            WHERE id=?

            """,

            (
                nome,
                cpf,
                cargo,
                departamento,
                data_admissao,
                telefone,
                email,
                id
            )
        )


        if cursor.rowcount > 0:

            registrar_atividade(
                cursor,
                "Funcionário atualizado",
                f"{nome} - {departamento}"
            )

        conexao.commit()

        conexao.close()

        return redirect("/funcionarios")



    cursor.execute(
        "SELECT * FROM funcionarios WHERE id=?",
        (id,)
    )


    funcionario = cursor.fetchone()

    if funcionario is None:
        conexao.close()
        return redirect("/funcionarios")

    cursor.execute("SELECT * FROM cargos ORDER BY nome")
    cargos = cursor.fetchall()

    cursor.execute("SELECT * FROM departamentos ORDER BY nome")
    departamentos = cursor.fetchall()

    conexao.close()

    return render_template(
        "editar_funcionario.html",
        funcionario=funcionario,
        cargos=cargos,
        departamentos=departamentos
    )
@app.route("/departamentos")
def departamentos():

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            d.id,
            d.nome,
            d.descricao,
            COUNT(f.id) AS total_funcionarios,
            COUNT(DISTINCT f.cargo) AS total_cargos

        FROM departamentos d

        LEFT JOIN funcionarios f
            ON d.nome = f.departamento COLLATE NOCASE

        GROUP BY d.id, d.nome, d.descricao

        ORDER BY d.nome
    """)

    departamentos = cursor.fetchall()

    conexao.close()

    return render_template(
        "departamentos.html",
        departamentos=departamentos
    )

@app.route("/departamento/<int:id>/funcionarios")
def funcionarios_departamento(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT * FROM departamentos WHERE id = ?",
        (id,)
    )

    departamento = cursor.fetchone()

    if departamento is None:
        conexao.close()
        return redirect("/departamentos")

    cursor.execute(
        """
        SELECT * FROM funcionarios
        WHERE departamento = ? COLLATE NOCASE
        ORDER BY nome
        """,
        (departamento[1],)
    )

    funcionarios = cursor.fetchall()

    conexao.close()

    return render_template(
        "funcionarios_departamento.html",
        departamento=departamento,
        funcionarios=funcionarios
    )

@app.route("/novo_departamento", methods=["GET", "POST"])
def novo_departamento():

    if "usuario" not in session:
        return redirect("/")

    if request.method == "POST":

        nome = request.form["nome"].strip()
        descricao = request.form.get("descricao", "")

        if not nome:
            return "Informe o nome do departamento", 400

        conexao = sqlite3.connect(BANCO_DADOS)
        cursor = conexao.cursor()

        cursor.execute(
            "SELECT id FROM departamentos WHERE nome = ? COLLATE NOCASE",
            (nome,)
        )

        if cursor.fetchone():
            conexao.close()
            return "Este departamento já existe", 400

        cursor.execute(
            """
            INSERT INTO departamentos (nome, descricao)
            VALUES (?, ?)
            """,
            (nome, descricao)
        )

        registrar_atividade(
            cursor,
            "Departamento cadastrado",
            nome
        )

        conexao.commit()
        conexao.close()

        return redirect("/departamentos")

    return render_template("novo_departamento.html")


@app.route("/editar_departamento/<int:id>", methods=["GET", "POST"])
def editar_departamento(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT * FROM departamentos WHERE id = ?",
        (id,)
    )

    departamento = cursor.fetchone()

    if departamento is None:
        conexao.close()
        return redirect("/departamentos")

    if request.method == "POST":

        nome = request.form["nome"].strip()
        descricao = request.form.get("descricao", "")
        nome_antigo = departamento[1]

        if not nome:
            conexao.close()
            return "Informe o nome do departamento", 400

        cursor.execute(
            "SELECT id FROM departamentos WHERE nome = ? COLLATE NOCASE AND id != ?",
            (nome, id)
        )

        if cursor.fetchone():
            conexao.close()
            return "Este departamento já existe", 400

        cursor.execute(
            """
            UPDATE departamentos
            SET nome = ?, descricao = ?
            WHERE id = ?
            """,
            (nome, descricao, id)
        )

        cursor.execute(
            """
            UPDATE funcionarios
            SET departamento = ?
            WHERE departamento = ? COLLATE NOCASE
            """,
            (nome, nome_antigo)
        )

        conexao.commit()
        conexao.close()

        return redirect("/departamentos")

    conexao.close()

    return render_template(
        "editar_departamento.html",
        departamento=departamento
    )



@app.route("/excluir_departamento/<int:id>", methods=["POST"])
def excluir_departamento(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT nome FROM departamentos WHERE id = ?",
        (id,)
    )

    departamento = cursor.fetchone()

    if departamento is None:
        conexao.close()
        return redirect("/departamentos")

    cursor.execute(
        """
        SELECT COUNT(*) FROM funcionarios
        WHERE departamento = ? COLLATE NOCASE
        """,
        (departamento[0],)
    )

    total_funcionarios = cursor.fetchone()[0]

    if total_funcionarios > 0:
        conexao.close()

        return "Não é possível excluir um departamento que possui funcionários vinculados.", 400

    cursor.execute(
        "DELETE FROM departamentos WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/departamentos")

@app.route("/ferias")
def ferias():

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()
    hoje = date.today().isoformat()

    cursor.execute("""
        UPDATE ferias

        SET status = CASE

            WHEN data_inicio > ? THEN 'Programadas'

            WHEN data_fim < ? THEN 'Concluídas'

            ELSE 'Em andamento'

        END

        WHERE status != 'Canceladas'

    """, (hoje, hoje))

    conexao.commit()

    cursor.execute("""
        SELECT
            ferias.id,
            funcionarios.nome,
            funcionarios.departamento,
            ferias.data_inicio,
            ferias.data_fim,
            ferias.quantidade_dias,
            ferias.status,
            ferias.observacoes

        FROM ferias

        INNER JOIN funcionarios
            ON ferias.funcionario_id = funcionarios.id

        ORDER BY ferias.data_inicio DESC
    """)

    ferias = cursor.fetchall()

    conexao.close()

    return render_template(
        "ferias.html",
        ferias=ferias
    )

@app.route("/nova_ferias", methods=["GET", "POST"])
def nova_ferias():

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    if request.method == "POST":

        funcionario_id = request.form["funcionario_id"]
        data_inicio = request.form["data_inicio"]
        data_fim = request.form["data_fim"]
        observacoes = request.form.get("observacoes", "")

        try:
            inicio = date.fromisoformat(data_inicio)
            fim = date.fromisoformat(data_fim)

        except ValueError:
            conexao.close()
            return "Informe datas válidas", 400

        if fim < inicio:
            conexao.close()
            return "A data final não pode ser anterior à inicial", 400

        quantidade_dias = (fim - inicio).days + 1

        cursor.execute(
            "SELECT id FROM funcionarios WHERE id = ?",
            (funcionario_id,)
        )

        if cursor.fetchone() is None:
            conexao.close()
            return "Funcionário não encontrado", 400

        cursor.execute(
            """
            SELECT id FROM ferias
            WHERE funcionario_id = ?
            AND status != 'Canceladas'
            AND data_inicio <= ?
            AND data_fim >= ?
            """,
            (funcionario_id, data_fim, data_inicio)
        )

        if cursor.fetchone():
            conexao.close()
            return "O funcionário já possui férias nesse período", 400

        cursor.execute(
            """
            INSERT INTO ferias (
                funcionario_id,
                data_inicio,
                data_fim,
                quantidade_dias,
                status,
                observacoes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                funcionario_id,
                data_inicio,
                data_fim,
                quantidade_dias,
                "Programadas",
                observacoes
            )
        )

        conexao.commit()
        conexao.close()

        return redirect("/ferias")

    cursor.execute(
        "SELECT id, nome FROM funcionarios ORDER BY nome"
    )

    funcionarios = cursor.fetchall()

    conexao.close()

    return render_template(
        "nova_ferias.html",
        funcionarios=funcionarios
    
    )



@app.route("/editar_ferias/<int:id>", methods=["GET", "POST"])
def editar_ferias(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT * FROM ferias WHERE id = ?",
        (id,)
    )

    registro = cursor.fetchone()

    if registro is None:
        conexao.close()
        return redirect("/ferias")

    if request.method == "POST":

        data_inicio = request.form["data_inicio"]
        data_fim = request.form["data_fim"]
        status = request.form["status"]
        observacoes = request.form.get("observacoes", "")

        try:
            inicio = date.fromisoformat(data_inicio)
            fim = date.fromisoformat(data_fim)

        except ValueError:
            conexao.close()
            return "Informe datas válidas", 400

        if fim < inicio:
            conexao.close()
            return "Período inválido", 400

        if status not in (
            "Programadas",
            "Em andamento",
            "Concluídas",
            "Canceladas"
        ):
            conexao.close()
            return "Status inválido", 400

        quantidade_dias = (fim - inicio).days + 1

        if status != "Canceladas":

            cursor.execute("""
                SELECT id FROM ferias
                WHERE funcionario_id = ?
                AND id != ?
                AND status != 'Canceladas'
                AND data_inicio <= ?
                AND data_fim >= ?
            """, (registro[1], id, data_fim, data_inicio))

            if cursor.fetchone():
                conexao.close()
                return "Já existem férias nesse período", 400

        cursor.execute("""
            UPDATE ferias SET
                data_inicio = ?,
                data_fim = ?,
                quantidade_dias = ?,
                status = ?,
                observacoes = ?
            WHERE id = ?
        """, (
            data_inicio,
            data_fim,
            quantidade_dias,
            status,
            observacoes,
            id
        ))

        conexao.commit()
        conexao.close()

        return redirect("/ferias")

    cursor.execute(
        "SELECT nome FROM funcionarios WHERE id = ?",
        (registro[1],)
    )

    funcionario = cursor.fetchone()

    conexao.close()

    return render_template(
        "editar_ferias.html",
        registro=registro,
        funcionario=funcionario
    )

@app.route("/documentos")
def documentos():

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            documentos.id,
            funcionarios.nome,
            documentos.tipo,
            documentos.nome_arquivo,
            documentos.data_envio

        FROM documentos

        INNER JOIN funcionarios
            ON documentos.funcionario_id = funcionarios.id

        ORDER BY documentos.id DESC
    """)

    documentos = cursor.fetchall()

    conexao.close()

    return render_template(
        "documentos.html",
        documentos=documentos
    )


@app.route("/novo_documento", methods=["GET", "POST"])
def novo_documento():

    if "usuario" not in session:
        return redirect("/")

    if os.getenv("DEMO_MODE") == "1":
        return "Envio de documentos desativado no ambiente demonstrativo.", 403

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    if request.method == "POST":

        funcionario_id = request.form["funcionario_id"]
        tipo = request.form["tipo"].strip()
        arquivo = request.files.get("arquivo")

        if not tipo or not arquivo or not arquivo.filename:
            conexao.close()
            return "Preencha todos os campos", 400

        nome_arquivo = secure_filename(arquivo.filename)

        extensao = nome_arquivo.rsplit(".", 1)[-1].lower()

        if "." not in nome_arquivo or extensao not in EXTENSOES_PERMITIDAS:
            conexao.close()
            return "Formato de arquivo não permitido", 400

        cursor.execute(
            "SELECT id FROM funcionarios WHERE id = ?",
            (funcionario_id,)
        )

        if cursor.fetchone() is None:
            conexao.close()
            return "Funcionário não encontrado", 400

        nome_unico = f"{uuid4().hex}.{extensao}"

        os.makedirs(
            app.config["UPLOAD_FOLDER"],
            exist_ok=True
        )

        caminho = os.path.join(
            app.config["UPLOAD_FOLDER"],
            nome_unico
        )

        arquivo.save(caminho)

        data_envio = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            INSERT INTO documentos (
                funcionario_id,
                tipo,
                nome_arquivo,
                caminho,
                data_envio
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            funcionario_id,
            tipo,
            nome_arquivo,
            nome_unico,
            data_envio
        ))

        conexao.commit()
        conexao.close()

        return redirect("/documentos")

    cursor.execute(
        "SELECT id, nome FROM funcionarios ORDER BY nome"
    )

    funcionarios = cursor.fetchall()

    conexao.close()

    return render_template(
        "novo_documento.html",
        funcionarios=funcionarios
    )

@app.route("/documento/<int:id>")
def acessar_documento(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT caminho, nome_arquivo
        FROM documentos
        WHERE id = ?
    """, (id,))

    documento = cursor.fetchone()

    conexao.close()

    if documento is None:
        return "Documento não encontrado", 404

    baixar = request.args.get("download") == "1"

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        documento[0],
        as_attachment=baixar,
        download_name=documento[1]
    )

@app.route("/excluir_documento/<int:id>", methods=["POST"])
def excluir_documento(id):

    if "usuario" not in session:
        return redirect("/")

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT caminho FROM documentos WHERE id = ?",
        (id,)
    )

    documento = cursor.fetchone()

    if documento is None:
        conexao.close()
        return redirect("/documentos")

    caminho = os.path.join(
        app.config["UPLOAD_FOLDER"],
        documento[0]
    )

    if os.path.isfile(caminho):
        os.remove(caminho)

    cursor.execute(
        "DELETE FROM documentos WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/documentos")


@app.route("/relatorios")
def relatorios():

    if "usuario" not in session:
        return redirect("/")

    return render_template("relatorios.html")

@app.route("/exportar/<tipo>")
def exportar_relatorio(tipo):

    if "usuario" not in session:
        return redirect("/")

    relatorios = {

        "funcionarios": {
            "titulo": "Funcionários",
            "colunas": [
                "Nome", "CPF", "Cargo", "Departamento",
                "Admissão", "Telefone", "E-mail"
            ],
            "consulta": """
                SELECT nome, cpf, cargo, departamento,
                       data_admissao, telefone, email
                FROM funcionarios
                ORDER BY nome
            """
        },

        "departamentos": {
            "titulo": "Departamentos",
            "colunas": [
                "Departamento", "Total de funcionários"
            ],
            "consulta": """
                SELECT d.nome, COUNT(f.id)
                FROM departamentos d
                LEFT JOIN funcionarios f
                    ON d.nome = f.departamento COLLATE NOCASE
                GROUP BY d.id, d.nome
                ORDER BY d.nome
            """
        },

        "ferias": {
            "titulo": "Férias",
            "colunas": [
                "Funcionário", "Departamento",
                "Início", "Término", "Dias", "Status"
            ],
            "consulta": """
                SELECT f.nome, f.departamento,
                       fe.data_inicio, fe.data_fim,
                       fe.quantidade_dias,
                       CASE
                           WHEN fe.status = 'Canceladas'
                               THEN 'Canceladas'
                           WHEN fe.data_inicio > DATE('now', 'localtime')
                               THEN 'Programadas'
                           WHEN fe.data_fim < DATE('now', 'localtime')
                               THEN 'Concluídas'
                           ELSE 'Em andamento'
                       END
                FROM ferias fe
                INNER JOIN funcionarios f
                    ON fe.funcionario_id = f.id
                ORDER BY fe.data_inicio
            """
        }

    }

    if tipo not in relatorios:
        return "Relatório não encontrado", 404

    relatorio = relatorios[tipo]

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute(relatorio["consulta"])

    dados = cursor.fetchall()

    conexao.close()

    workbook = Workbook()
    planilha = workbook.active

    planilha.title = relatorio["titulo"]

    planilha.append(relatorio["colunas"])

    for linha in dados:

        planilha.append(linha)

        for celula in planilha[planilha.max_row]:
            if isinstance(celula.value, str):
                celula.data_type = "s"

    # Formatação do cabeçalho

    for celula in planilha[1]:

        celula.font = Font(
            bold=True,
            color="FFFFFF"
        )

        celula.fill = PatternFill(
            fill_type="solid",
            fgColor="111827"
        )

        celula.alignment = Alignment(
            horizontal="center"
        )

    # Ajustar largura das colunas

    for coluna in planilha.columns:

        largura = max(
            len(str(celula.value or ""))
            for celula in coluna
        )

        planilha.column_dimensions[
            coluna[0].column_letter
        ].width = min(largura + 5, 60)

    planilha.freeze_panes = "A2"

    planilha.auto_filter.ref = planilha.dimensions

    arquivo = BytesIO()

    workbook.save(arquivo)

    arquivo.seek(0)

    return send_file(
        arquivo,
        as_attachment=True,
        download_name=f"relatorio_{tipo}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.route("/configuracoes")
def configuracoes():

    if "usuario" not in session:
        return redirect("/")

    return render_template(
        "configuracoes.html",
        usuario=session["usuario"]
    )

def criar_dados_demo():

    if os.getenv("DEMO_MODE") != "1":
        return

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM funcionarios")

    if cursor.fetchone()[0] > 0:
        conexao.close()
        return

    departamentos = [
        ("Tecnologia", "Departamento de tecnologia"),
        ("Financeiro", "Gestão financeira"),
        ("Recursos Humanos", "Gestão de pessoas"),
        ("Comercial", "Gestão comercial")
    ]

    cursor.executemany(
        "INSERT INTO departamentos (nome, descricao) VALUES (?, ?)",
        departamentos
    )

    funcionarios = [
        ("Lucas Almeida", "Desenvolvedor Jr.", "Tecnologia"),
        ("Mariana Costa", "Analista Financeiro", "Financeiro"),
        ("Pedro Martins", "Assistente de RH", "Recursos Humanos"),
        ("Camila Ribeiro", "Analista Comercial", "Comercial"),
        ("Rafael Santos", "Analista de TI", "Tecnologia"),
        ("Juliana Lima", "Assistente Administrativo", "Financeiro")
    ]

    cursor.executemany(
        """
        INSERT INTO funcionarios
        (nome, cargo, departamento)
        VALUES (?, ?, ?)
        """,
        funcionarios
    )

    cursor.executemany(
        "INSERT OR IGNORE INTO cargos (nome) VALUES (?)",
        [(funcionario[1],) for funcionario in funcionarios]
    )

    conexao.commit()
    conexao.close()


def criar_usuario_demo():

    email = os.getenv("DEMO_EMAIL")
    senha = os.getenv("DEMO_PASSWORD")

    if not email or not senha:
        return

    conexao = sqlite3.connect(BANCO_DADOS)
    cursor = conexao.cursor()

    senha_hash = bcrypt.generate_password_hash(senha).decode("utf-8")

    cursor.execute(
    """
    INSERT INTO usuarios (email, senha)
    VALUES (?, ?)
    ON CONFLICT(email)
    DO UPDATE SET senha = excluded.senha
    """,
    (email, senha_hash)
)

    conexao.commit()
    conexao.close()


criar_banco()
criar_usuario_demo()
criar_dados_demo()

if __name__ == "__main__":
    app.run(debug=False)