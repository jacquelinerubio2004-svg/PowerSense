import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_NAME = "database.db"

def conectar_db():
    return sqlite3.connect(DB_NAME)

def crear_tablas():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consumo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            consumo REAL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def registrar_usuario(nombre, correo, password):
    password_hash = generate_password_hash(password)

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO usuarios (nombre, correo, password) VALUES (?, ?, ?)",
        (nombre, correo, password_hash)
    )
    conn.commit()
    conn.close()

def login_usuario(correo, password):
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nombre, password FROM usuarios WHERE correo = ?",
        (correo,)
    )
    usuario = cursor.fetchone()
    conn.close()

    if usuario and check_password_hash(usuario[2], password):
        return usuario

    return None