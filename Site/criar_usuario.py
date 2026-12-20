
import sqlite3
from pathlib import Path
from getpass import getpass
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

email = input("Digite o e-mail: ").strip().lower()
senha = getpass("Digite a senha: ")
confirmacao = getpass("Confirme a senha: ")

if not email or "@" not in email:
    print("E-mail inválido.")
    raise SystemExit

if len(senha) < 8 or len(senha.encode("utf-8")) > 72:
    print("A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes.")
    raise SystemExit

if senha != confirmacao:
    print("As senhas não coincidem.")
    raise SystemExit

senha_hash = bcrypt.generate_password_hash(senha).decode("utf-8")

caminho_banco = Path(__file__).resolve().parent / "banco.db"

conexao = sqlite3.connect(caminho_banco)
cursor = conexao.cursor()

try:

    cursor.execute(
        "INSERT INTO usuarios (email, senha) VALUES (?, ?)",
        (email, senha_hash)
    )

    conexao.commit()

    print("Usuário criado com sucesso!")

except sqlite3.IntegrityError:

    print("Este e-mail já está cadastrado.")

finally:

    conexao.close()
