from flask import Flask, render_template, request, redirect, session
import sqlite3
from database import crear_tablas

app = Flask(__name__)
app.secret_key = "powersense_secret"

# ---------- LOGIN ----------
@app.route("/", methods=["GET"])
def index():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    correo = request.form["correo"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nombre FROM usuarios WHERE correo = ? AND password = ?",
        (correo, password)
    )
    usuario = cursor.fetchone()
    conn.close()

    if usuario:
        session["usuario_id"] = usuario[0]
        session["nombre"] = usuario[1]
        return redirect("/dashboard")
    else:
        return "Correo o contraseña incorrectos"

# ---------- REGISTRO ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre = request.form["nombre"]
        correo = request.form["correo"]
        password = request.form["password"]

        try:
            conn = sqlite3.connect("database.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO usuarios (nombre, correo, password) VALUES (?, ?, ?)",
                (nombre, correo, password)
            )
            conn.commit()
            conn.close()
            return redirect("/")
        except:
            return "Ese correo ya existe"

    return render_template("register.html")

# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "usuario_id" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT consumo, fecha FROM consumo WHERE usuario_id = ? ORDER BY fecha DESC",
        (session["usuario_id"],)
    )
    historial = cursor.fetchall()

    consumo_actual = historial[0][0] if historial else 0

    conn.close()

    return render_template(
        "dashboard.html",
        nombre=session["nombre"],
        consumo=consumo_actual,
        historial=historial
    )

# ---------- ACTUALIZAR CONSUMO ----------
@app.route("/actualizar", methods=["POST"])
def actualizar():
    if "usuario_id" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO consumo (usuario_id, consumo) VALUES (?, ?)",
        (session["usuario_id"], 650)
    )
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    crear_tablas()
    app.run(debug=True)